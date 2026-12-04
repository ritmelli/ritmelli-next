import json
import threading
from pathlib import Path

import pytest

from ritmelli.audio.feeder import Feed
from ritmelli.audio.feeder_test import Tape, music, opener
from ritmelli.audio.lap_test import no_dll
from ritmelli.audio.messages import DryOut, Load
from ritmelli.audio.ring_test import text as text
from ritmelli.audio.sound import Hour, Sound
from ritmelli.audio.sound_test import Heard, Realtime, drawer, reading


def late(lap_ms: float, state: str) -> object:
    hour = Hour()
    hour.add(DryOut(0.0, lap_ms, state, 1, -20.0))
    line = hour.ended(360000)
    return None if line is None else line["late"]


class Counted:
    def __init__(self) -> None:
        self.added: list[DryOut] = []
        self.played: list[int] = []
        self.twice = threading.Event()

    def add(self, dry_out: DryOut) -> None:
        self.added.append(dry_out)

    def ended(self, blocks_played: int) -> dict[str, object] | None:
        self.played.append(blocks_played)
        if [played for played in self.played if played][1:]:
            self.twice.set()
        return {"kind": "hour", "played": blocks_played} if blocks_played else None


def pumped(
    text: str, log: Path | None, monkeypatch: pytest.MonkeyPatch
) -> tuple[Counted, list[DryOut], bool]:
    counted = Counted()
    monkeypatch.setattr("ritmelli.audio.sound.Hour", lambda: counted)
    heard, tape = Heard(), opener(Tape(music(0.5), None))
    sound = Sound(
        reading(text, 0)[0], no_dll, tape, drawer(), 12000, Realtime(), heard, log, None
    )
    sound.start()
    sound.feed(0, Feed(1, "a.webm", 0.0, False, False))
    sound.send(Load(7, 0, 1, 0.0))
    went_on = counted.twice.wait(1)
    sound.stop()
    return counted, [event for event, _ in heard if isinstance(event, DryOut)], went_on


def test_a_dry_out_playing_counts_a_late_block_each_10_ms_past_20_ms() -> None:
    playing = [late(lap_ms, "playing") for lap_ms in (21.0, 150.0, 20.01, 20.0, 2.0)]
    in_a_transition = [late(21.0, state) for state in ("planning", "overlap")]
    quiet = late(150.0, "silent")
    assert (playing, in_a_transition, quiet) == ([1, 13, 1, 0, 0], [1, 1], 0)


def test_an_hour_of_music_with_2_late_blocks_is_over_and_with_1_is_not() -> None:
    hour = Hour()
    hour.add(DryOut(0.0, 21.0, "playing", 1, -20.0))
    first = [hour.ended(359999), hour.ended(360000)]
    for _ in range(2):
        hour.add(DryOut(0.0, 21.0, "playing", 1, -20.0))
    second = [hour.ended(719999), hour.ended(720000)]
    assert first == [None, {"kind": "hour", "late": 1, "over": False}]
    assert second == [None, {"kind": "hour", "late": 2, "over": True}]


def test_the_pump_hands_each_dry_out_to_the_hour_and_logs_each_hour_it_ends(
    text: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    kept = tmp_path / "m1.jsonl"
    counted, dry_outs, went_on = pumped(text, kept, monkeypatch)
    assert went_on and counted.added == dry_outs != []
    lines = [json.loads(line) for line in kept.read_text("utf-8").splitlines()]
    hours = [line for line in lines if line.get("kind") == "hour"]
    assert [line["played"] for line in hours] == [p for p in counted.played if p]
    assert pumped(text, None, monkeypatch)[2]
