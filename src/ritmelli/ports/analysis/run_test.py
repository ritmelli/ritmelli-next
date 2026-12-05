import sys
import threading
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import NamedTuple

import pytest

from ritmelli.kernel import Event
from ritmelli.ports.analysis import run
from ritmelli.ports.analysis.effects import (
    AnalysisFailed,
    AnalyzeTrack,
    StopAnalysis,
    TrackAnalyzed,
)
from ritmelli.ports.process.child import Child, open_below_normal

pytestmark = [
    pytest.mark.skipif(sys.platform != "win32", reason="Windows processes"),
    pytest.mark.filterwarnings("error::pytest.PytestUnhandledThreadExceptionWarning"),
]
ANSWERS = """
import json
import sys
asked = json.load(sys.stdin)
sent = {"stream": "one.flac", "duration": 240.0, "ffmpeg": "ffmpeg.exe", "downbeat": "downbeat.onnx"}
answer = {"lufs": -9.5, "start": 96.0, "end": None}
print(json.dumps(answer if asked == sent else {"error": str(asked)}))
"""
FAILS = """
import sys
sys.stdin.read()
print('{"error": "ffmpeg found no audio"}')
"""
QUITS = "import sys; sys.stdin.read(); sys.exit(3)"
SLEEPS = "import time; time.sleep(30)"
MEASURED = (-9.5, 96.0, None)


class Opened(NamedTuple):
    argv: list[str]
    timeout: float | None
    child: Child
    threads: set[threading.Thread]


def faked(monkeypatch: pytest.MonkeyPatch, *scripts: str) -> list[Opened]:
    opened: list[Opened] = []

    def open_script(
        argv: Sequence[str],
        heard: Callable[[str | None], None],
        said: Callable[[str], None],
        timeout: float | None,
    ) -> Child:
        before = set(threading.enumerate())
        script = [sys.executable, "-c", scripts[len(opened)]]
        child = open_below_normal(script, heard, said, timeout)
        started = set(threading.enumerate()) - before
        opened.append(Opened([*argv], timeout, child, started))
        return child

    monkeypatch.setattr(run, "open_below_normal", open_script)
    monkeypatch.setattr(run, "_paths", {})
    monkeypatch.setattr(run, "_running", {})
    run.use(Path("ffmpeg.exe"), Path("downbeat.onnx"))
    return opened


def ended(opened: list[Opened]) -> list[int | None]:
    codes = [each.child.wait(2.0) for each in opened]
    for each, code in zip(opened, codes, strict=True):
        if code is not None:
            for thread in each.threads:
                thread.join()
    return codes


@pytest.mark.timeout(5)
def test_the_child_reads_the_request_and_its_answer_comes_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    opened = faked(monkeypatch, ANSWERS)
    asked = AnalyzeTrack("r1", "one.flac", 240.0)
    events: list[Event] = []
    run.analyze_track(asked, events.append)
    assert ended(opened) == [0]
    assert events == [TrackAnalyzed(asked, *MEASURED)]
    this_python = [sys.executable, "-m", "ritmelli.app", "--analyze"]
    assert [(each.argv, each.timeout) for each in opened] == [(this_python, 180.0)]


@pytest.mark.timeout(5)
def test_an_error_line_fails_with_its_text(monkeypatch: pytest.MonkeyPatch) -> None:
    opened = faked(monkeypatch, FAILS)
    asked = AnalyzeTrack("r1", "one.flac")
    events: list[Event] = []
    run.analyze_track(asked, events.append)
    assert ended(opened) == [0]
    assert events == [AnalysisFailed(asked, "ffmpeg found no audio")]


@pytest.mark.timeout(5)
def test_a_child_that_quits_and_a_child_past_the_time_limit_fail_apart(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    opened = faked(monkeypatch, QUITS, SLEEPS)
    asked = AnalyzeTrack("r1", "one.flac")
    events: list[Event] = []
    run.analyze_track(asked, events.append)
    ended(opened)
    monkeypatch.setattr(run, "ANALYZE_S", 0.2)
    run.analyze_track(asked, events.append)
    assert ended(opened) == [3, 1]
    assert events == [
        AnalysisFailed(asked, "the analysis ended with no answer"),
        AnalysisFailed(asked, "the analysis passed 0.2 s"),
    ]


@pytest.mark.timeout(5)
def test_a_stop_kills_the_live_child_and_only_stop_analysis_answers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    opened = faked(monkeypatch, SLEEPS, SLEEPS)
    first, second = AnalyzeTrack("r1", "one.flac"), AnalyzeTrack("r2", "two.flac")
    events: list[Event] = []
    run.analyze_track(first, events.append)
    run.stop_analysis(StopAnalysis(), events.append)
    run.stop_analysis(StopAnalysis(), events.append)
    run.analyze_track(second, events.append)
    run.close()
    assert ended(opened) == [1, 1]
    assert events == [AnalysisFailed(first, "stopped")]


@pytest.mark.timeout(5)
def test_a_second_request_kills_the_first_and_only_the_second_answers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    opened = faked(monkeypatch, SLEEPS, ANSWERS)
    first, second = (
        AnalyzeTrack("r1", "one.flac"),
        AnalyzeTrack("r2", "one.flac", 240.0),
    )
    events: list[Event] = []
    run.analyze_track(first, events.append)
    run.analyze_track(second, events.append)
    assert ended(opened) == [1, 0]
    assert events == [TrackAnalyzed(second, *MEASURED)]


@pytest.mark.timeout(5)
def test_with_no_use_nothing_opens_and_the_exe_runs_itself(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    opened = faked(monkeypatch, ANSWERS)
    monkeypatch.setattr(run, "_paths", {})
    asked = AnalyzeTrack("r1", "one.flac")
    events: list[Event] = []
    run.analyze_track(asked, events.append)
    assert (events, opened) == (
        [AnalysisFailed(asked, "the analysis is not set up")],
        [],
    )
    run.use(Path("ffmpeg.exe"), Path("downbeat.onnx"))
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    run.analyze_track(asked, events.append)
    assert ended(opened) == [0]
    assert [each.argv for each in opened] == [[sys.executable, "--analyze"]]
