import json
import threading
import time
from pathlib import Path

import pytest

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.core.meters import Levels
from ritmelli.audio.feeder import Feed
from ritmelli.audio.feeder_test import Tape, music, opener
from ritmelli.audio.messages import BLOCK, DryOut, Load
from ritmelli.audio.ring_test import text as text
from ritmelli.audio.sound import Hour, Metered, Sound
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
    sound = Sound(reading(text, 0)[0], tape, drawer(), 12000, Realtime(), heard, log)
    sound.start()
    sound.feed(Feed(1, "a.webm", 0.0, False, False))
    sound.send(Load(7, 0, 1, 0.0))
    went_on = counted.twice.wait(1)
    sound.stop()
    return counted, [event for event, _ in heard if isinstance(event, DryOut)], went_on


def test_a_dry_out_playing_counts_a_late_block_each_10_ms_past_20_ms() -> None:
    playing = [late(lap_ms, "playing") for lap_ms in (21.0, 150.0, 20.01, 20.0, 2.0)]
    quiet = [late(150.0, state) for state in ("silent", "loading")]
    assert (playing, quiet) == ([1, 13, 1, 0, 0], [0, 0])


def test_an_hour_of_music_with_2_late_blocks_is_over_and_with_1_is_not() -> None:
    hour = Hour()
    hour.add(DryOut(0.0, 21.0, "playing", 1, -20.0))
    first = [hour.ended(359999), hour.ended(360000)]
    for _ in range(2):
        hour.add(DryOut(0.0, 21.0, "playing", 1, -20.0))
    second = [hour.ended(719999), hour.ended(720000), hour.ended(720001)]
    assert first == [None, {"kind": "hour", "late": 1, "over": False}]
    assert second == [None, {"kind": "hour", "late": 2, "over": True}, None]


def test_the_mixer_of_the_sound_counts_only_the_blocks_it_plays() -> None:
    deck = Deck(2)
    mixer = Metered(deck, Levels(0.85), {}, lambda: None)
    mixer.render()
    mixer.inbox.append(Load(7, 0, 1, 0.0))
    mixer.render()
    for _ in range(2):
        deck.put(1, music(0.5))
    deck.end(1, 2 * BLOCK)
    for _ in range(4):
        mixer.render()
    assert mixer.blocks_played == 2


def test_the_pump_hands_each_dry_out_to_the_hour_and_logs_each_hour_it_ends(
    text: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    began, kept = time.time(), tmp_path / "m1.jsonl"
    counted, dry_outs, went_on = pumped(text, kept, monkeypatch)
    assert went_on and counted.added == dry_outs != []
    lines = [json.loads(line) for line in kept.read_text("utf-8").splitlines()]
    hours = [line for line in lines if line.get("kind") == "hour"]
    assert [line["played"] for line in hours] == [p for p in counted.played if p]
    assert all(began <= line["time"] for line in hours)
    counted, dry_outs, went_on = pumped(text, None, monkeypatch)
    assert went_on and counted.added == dry_outs != []
