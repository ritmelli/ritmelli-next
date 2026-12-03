import json
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from ritmelli.kernel import Event
from ritmelli.ports.voice_changer import effects, run

STOPPED = [("send", "stop"), ("close",), ("wait", 5.0), ("kill",), ("wait", 5.0)]
KILLED = [("kill",), ("wait", 5.0)]
Heard = Callable[[str | None], None]


def prepare_two_voices(monkeypatch: pytest.MonkeyPatch, opener: object) -> None:
    monkeypatch.setattr(run, "open_child", opener)
    monkeypatch.setattr(run, "configs", {})
    monkeypatch.setattr(run, "voice_changers", [])
    voices = {"deep": Path("deep"), "high": Path("high")}
    run.prepare(Path("engine"), voices, Path("ring.layout.json"))


class Child:
    def __init__(self, argv: list[str], heard: Heard) -> None:
        self.argv = argv
        self.heard = heard
        self.calls: list[tuple[object, ...]] = []

    def __getattr__(self, name: str) -> Callable[..., None]:
        return lambda *args: self.calls.append((name, *args))


class Opened(list[Child]):
    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        super().__init__()
        self.events: list[Event] = []
        prepare_two_voices(monkeypatch, self.open)

    def open(
        self, argv: list[str], heard: Heard, said: Callable[[str], None], timeout: None
    ) -> Child:
        said("opened")
        self.append(Child(argv, heard))
        return self[-1]

    def start(self, effect: effects.StartVoiceChanger) -> None:
        run.start_voice_changer(effect, self.events.append)

    def stop(self) -> None:
        run.stop_voice_changer(effects.StopVoiceChanger(), self.events.append)


def test_the_child_gets_the_folders_of_its_voice_and_a_voice_not_prepared_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    opened = Opened(monkeypatch)
    unknown = effects.StartVoiceChanger("other", None)
    opened.start(effects.StartVoiceChanger("high", 110.0))
    opened.start(unknown)
    [[*program, config]] = [child.argv for child in opened]
    assert program == [sys.executable, "-m", "ritmelli.app", "--voice-changer"]
    folders = {"voice_engine": "engine", "voice": "high", "layout": "ring.layout.json"}
    assert json.loads(config) == {**folders, "speaker_hz": 110.0}
    assert opened.events == [effects.VoiceChangerFailed(unknown, "voice")]
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    assert run.argv("{}") == [sys.executable, "--voice-changer", "{}"]


def test_each_line_of_the_child_gives_its_event_and_the_rest_goes_to_the_log(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    opened = Opened(monkeypatch)
    asked = effects.StartVoiceChanger("deep", None)
    opened.start(asked)
    reasons = ("filter", "voice", "engine", "card", "convert", "unknown")
    for line in ("ready", "listening 0.500", "measured 150.0 2.00", "loading"):
        opened[0].heard(line)
    for reason in reasons:
        opened[0].heard(f"error {reason} at the start")
    assert opened.events == [
        effects.VoiceChangerListening(asked, 0.5),
        effects.VoiceChangerMeasured(asked, 150.0),
        *(effects.VoiceChangerFailed(asked, reason) for reason in reasons[:5]),
        effects.VoiceChangerFailed(asked, "ended"),
    ]
    assert capsys.readouterr().err == (
        "voice changer: opened\nvoice changer: ready\nvoice changer: loading\n"
    )


def test_the_end_gives_ended_unless_an_error_or_a_stop_came_first(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    opened = Opened(monkeypatch)
    alone = effects.StartVoiceChanger("deep", None)
    failed = effects.StartVoiceChanger("high", None)
    stopped = effects.StartVoiceChanger("deep", 110.0)
    for each in (alone, failed, stopped, stopped):
        opened.start(each)
    opened[0].heard(None)
    opened[1].heard("error card no DirectML device")
    opened[1].heard(None)
    opened[2].heard("ready")
    opened.stop()
    opened[2].heard(None)
    opened[3].heard(None)
    assert opened.events == [
        effects.VoiceChangerFailed(alone, "ended"),
        effects.VoiceChangerFailed(failed, "card"),
    ]
    assert [child.calls for child in opened] == [KILLED, KILLED, STOPPED, KILLED]
