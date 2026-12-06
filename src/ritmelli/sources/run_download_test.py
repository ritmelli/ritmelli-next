import re
import time
from pathlib import Path

import pytest

from ritmelli.kernel import Event
from ritmelli.sources import run
from ritmelli.sources.effects import (
    ChannelFound,
    DownloadAudio,
    Downloaded,
    DownloadFailed,
    DownloadProgressed,
    FindChannel,
)
from ritmelli.sources.run_find_test import (
    HIT,
    SENT,
    plant_child_that_cannot_start,
    plant_once,
)
from ritmelli.sources.run_test import NOT_STARTED, plant_ask, plant_source


def test_a_download_sends_progress_then_its_file_and_when_it_came(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    onced = plant_once(monkeypatch)
    run.download_into(tmp_path)
    effect = DownloadAudio("j1", "planted:abcdefghijk")
    events: list[Event] = []
    run.download_audio(effect, events.append)
    assert events == []
    [(name, request, timeout, progress, done)] = onced
    sent = {"op": "download", "target": "abcdefghijk", "folder": str(tmp_path)}
    assert (name, request, timeout) == ("planted", sent, None)
    progress(0.5)
    before = time.strftime("%Y-%m-%dT%H:%M:%S")
    done({"file": "abcdefghijk.webm", "hit": SENT})
    added = vars(events[-1])["added"]
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d", added)
    assert before <= added <= time.strftime("%Y-%m-%dT%H:%M:%S")
    assert events == [
        DownloadProgressed("j1", 0.5),
        Downloaded(effect, "abcdefghijk.webm", HIT, added),
    ]


def test_a_download_with_no_folder_fails_without_a_child(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    onced = plant_once(monkeypatch)
    effect = DownloadAudio("j1", "planted:abcdefghijk")
    events: list[Event] = []
    run.download_audio(effect, events.append)
    assert events == [DownloadFailed(effect, "no download folder")]
    assert onced == []


def test_a_download_whose_child_cannot_start_fails_with_its_reason(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    plant_child_that_cannot_start(monkeypatch)
    monkeypatch.setattr(run, "downloads", tmp_path)
    effect = DownloadAudio("j1", "planted:abcdefghijk")
    events: list[Event] = []
    run.download_audio(effect, events.append)
    assert events == [DownloadFailed(effect, NOT_STARTED)]


def test_the_channel_is_asked_of_the_child_for_10_s_and_a_failure_only_logged(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    plant_source(monkeypatch)
    effect, events = FindChannel("planted:abcdefghijk"), list[Event]()
    asked = plant_ask(monkeypatch, "Lumen Vale")
    run.find_channel(effect, events.append)
    plant_ask(monkeypatch, ChildProcessError("the planted source quit"))
    run.find_channel(effect, events.append)
    assert events == [ChannelFound(effect, "Lumen Vale")]
    assert asked == [("planted", {"op": "channel", "target": "abcdefghijk"}, 10.0)]
    assert capsys.readouterr().err == (
        "channel: couldn't look up planted:abcdefghijk: the planted source quit\n"
    )
