import io
import json
import subprocess
from collections.abc import Callable, Generator
from contextlib import contextmanager
from pathlib import Path
from typing import ClassVar

import judge
import new
import old
import pytest

type Asked = list[tuple[object, ...]]
type Replay = Callable[[str], str]

DUCKED = {"db": 6.0, "ms": 30000}
OLD_STATE = {
    "queue": [{"qid": "a", "title": "Two"}, {"qid": "b", "title": "One"}],
    "shuffle": 0,
    "loop": 1,
    "monitor_on": 2,
    "mon_vol": 3,
    "volume_auto": 4,
    "abaixa": 5,
    "mic_mute": 6,
    "voice_monitor": 7,
    "voice_mon_vol": 8,
}
NEW_STATE = {
    "queue": {
        "items": [{"qid": "q0", "title": "Two"}, {"qid": "q1", "title": "One"}],
        "shuffle": 0,
    },
    "playback": {"repeat": 1},
    "mix": {"monitor": 2, "monitor_volume": 3, "auto_level": 4, "ducked": 5},
    "voice": {"muted": 6, "monitor": 7, "monitor_volume": 8},
}
ANSWERS = {
    "old": (json.dumps(OLD_STATE), {"entry": {"title": "Ends"}}),
    "new": (
        f"event: state\ndata: {json.dumps({'state': NEW_STATE})}\n",
        {"data": {"title": "Ends"}},
    ),
}
ACTED = {
    "move": {"position": 1, "to": 0},
    "remove": {"position": 0},
    "clear": {},
    "shuffle": {"on": True},
    "play": {"id": "ends", "repeat": True, "on_top": False},
    "monitor": {"on": False},
    "monitor_volume": {"level": 0.25},
    "auto_level": {"on": False},
    "mute": {"on": True},
    "voice_monitor": {"on": True},
    "voice_monitor_volume": {"level": 0.5},
    "duck": DUCKED,
}
REMOVE = """observe = ["shuffle", "repeat", "mix.monitor", "mix.monitor_volume",
    "mix.auto_level", "mix.ducked", "voice.muted", "voice.monitor",
    "voice.monitor_volume", "reply.title"]
[setup]
deck = "r1"
queue = []
expect = {shuffle = 0}
[[step]]
action = "remove"
"""


class Reply(io.BytesIO):
    status = 200


def asker(side: str) -> tuple[Asked, Callable[..., Reply]]:
    asked: Asked = []

    def ask(*call: object) -> Reply:
        asked.append(call)
        return Reply(ANSWERS[side][0].encode())

    return asked, ask


class Door:
    asked: ClassVar[Asked] = []

    def __init__(self, base: str, timeout: float) -> None:
        self.base, self.answer = base, ""

    def request(self, verb: str, path: str, body: str | None) -> None:
        self.asked.append((self.base, verb, path, body))
        state, said = ANSWERS[self.base]
        read = path in ("/api/state", "/api/events")
        self.answer = state if read else json.dumps(said)

    def getresponse(self) -> Reply:
        return Reply(self.answer.encode())


@pytest.fixture
def replay(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Replay:
    @contextmanager
    def apps(*_: object) -> Generator[dict[str, str]]:
        yield {"old": "old", "new": "new"}

    def replayed(script: str) -> str:
        tones: list[object] = []

        def tone(command: list[object], timeout: float) -> None:
            tones.append(command)

        (tmp_path / "s.toml").write_text(script, "utf-8")
        monkeypatch.setattr(judge, "_apps", apps)
        monkeypatch.setattr(judge, "HTTPConnection", Door)
        monkeypatch.setattr(Door, "asked", [])
        monkeypatch.setattr(subprocess, "check_call", tone)
        monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
        flags = ["--old", "o", "--python", "p", "--scratch", str(tmp_path / "s")]
        judge.main([*flags, str(tmp_path / "s.toml")])
        return capsys.readouterr().out

    return replayed


def test_each_side_sends_its_route_or_its_command_for_each_action() -> None:
    (olds, old_ask), (news, new_ask) = asker("old"), asker("new")
    for name, args in ACTED.items():
        old.ACTIONS[name](old_ask, args)
        new.ACTIONS[name](new_ask, args)
    assert olds == [
        ("/api/state", None),
        ("/api/queue/move", {"qid": "b", "to": 0}),
        ("/api/state", None),
        ("/api/queue/a", None, "DELETE"),
        ("/api/queue", None, "DELETE"),
        ("/api/settings", {"shuffle": True}),
        ("/api/play", {"id": "ends", "loop": True, "por_cima": False}),
        ("/api/settings", {"monitor_on": False}),
        ("/api/settings", {"mon_vol": 0.25}),
        ("/api/settings", {"volume_auto": False}),
        ("/api/settings", {"mic_mute": True}),
        ("/api/settings", {"voice_monitor": True}),
        ("/api/settings", {"voice_mon_vol": 0.5}),
        ("/api/abaixa", DUCKED),
    ]
    read = ("/api/events", None)
    sent = [(f"/api/command/{name}", args) for name, args in ACTED.items()]
    moved = ("/api/command/move", {"qid": "q1", "to": 0})
    removed = ("/api/command/remove", {"qid": "q0"})
    assert news == [read, moved, read, removed, *sent[2:]]


def test_each_side_reads_its_fields_and_a_step_its_own_observations(
    replay: Replay,
) -> None:
    step = (
        'args = {position = 1}\nobserve = ["queue.title_set", "reply.title"]\n'
        'expect = {"queue.title_set" = ["One", "Two"], "reply.title" = "Ends"}\n'
    )
    assert replay(f"{REMOVE}{step}") == "PASS s\n"
    assert ("old", "DELETE", "/api/queue/b", None) in Door.asked


def test_a_position_past_the_end_of_a_queue_fails_the_step(replay: Replay) -> None:
    step = "args = {position = 2}\nexpect = {shuffle = 0}\n"
    said = "FAIL s step 1: old has no entry at position 2\n"
    assert replay(f"{REMOVE}{step}") == said


def test_a_reply_with_no_title_reads_null() -> None:
    assert old.READERS["reply.title"]({"reply": {"ok": True}}) is None
    assert new.READERS["reply.title"]({"reply": {"ok": False}}) is None
