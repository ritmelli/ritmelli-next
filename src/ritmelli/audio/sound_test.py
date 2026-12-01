import json
import threading
import time
from collections.abc import Callable
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.core.meters import Levels
from ritmelli.audio.device import Memory
from ritmelli.audio.feeder import Feed
from ritmelli.audio.feeder_test import Frozen, Tape, music, opener
from ritmelli.audio.messages import BLOCK, AudioEvent, DryOut, Load, MusicGain, Started
from ritmelli.audio.ring import Layout, Ring
from ritmelli.audio.ring_test import NOW, opened
from ritmelli.audio.ring_test import text as text
from ritmelli.audio.sound import Metered, Sound


class Heard(list[tuple[AudioEvent, str]]):
    def __init__(self) -> None:
        super().__init__()
        self.changed = threading.Condition()

    def __call__(self, event: AudioEvent) -> None:
        with self.changed:
            self.append((event, threading.current_thread().name))
            self.changed.notify_all()

    def wait(self, kind: type[AudioEvent], count: int) -> bool:
        with self.changed:
            return self.changed.wait_for(
                lambda: sum(isinstance(event, kind) for event, _ in self) >= count, 1
            )


class Realtime(list[str]):
    def __call__(self) -> Callable[[], None]:
        self.append("enter")
        return lambda: self.append("undo")


def reading(
    text: str, behind: int
) -> tuple[Callable[[], tuple[Ring, Callable[[], None]]], NDArray[np.void]]:
    _, record = opened(text)
    reader = record["leitor"][0]
    reader["dono"][0], reader["batida"][0] = 1, NOW

    def read() -> int:
        reader["lido"][0] = record["escrito"][0] - behind
        return NOW

    ring = Ring(record.view(np.uint8), Layout.parse(text), read)
    return lambda: (ring, lambda: None), record


def test_a_load_plays_at_the_ring_target_and_starts_on_the_pump(text: str) -> None:
    open_ring, record = reading(text, BLOCK)
    heard = Heard()
    tape = opener(Tape(np.full((3000 * BLOCK, 2), 0.5, np.float32), None))
    sound = Sound(open_ring, tape, Realtime(), heard, None)
    assert sound.meter() is None
    sound.use(Memory(), 123)
    sound.start()
    sound.send(MusicGain(1.0))
    sound.feed(Feed(1, "a.webm", 0.0))
    sound.send(Load(7, 0, 1, 0.0))
    assert heard.wait(Started, 1)
    meter, target = sound.meter(), int(record["alvo"][0])
    played = bool((record["dados"][0] == 0.5).any())
    sound.stop()
    [started] = [event for event, _ in heard if isinstance(event, Started)]
    assert (started.token, started.seconds, target) == (7, 0.0, 123)
    assert {name for _, name in heard} == {"ritmelli-pump"}
    assert meter is not None and meter.frame > started.frame
    assert (meter.ring, meter.readers, played) == (True, 1, True)


def test_halt_and_stop_free_a_stuck_read_and_stop_joins_the_threads(text: str) -> None:
    first, second, realtime = Frozen(), Frozen(), Realtime()
    tape = opener(first, second)
    sound = Sound(reading(text, BLOCK)[0], tape, realtime, Heard(), None)
    sound.start()
    ours = [t for t in threading.enumerate() if t.name.startswith("ritmelli-")]
    sound.feed(Feed(1, "a.webm", 0.0))
    assert first.reading.wait(1)
    sound.halt()
    assert first.closed.wait(1)
    sound.feed(Feed(2, "a.webm", 0.0))
    assert second.reading.wait(1)
    began = time.monotonic()
    sound.stop()
    assert (time.monotonic() - began < 1, second.closed.is_set()) == (True, True)
    names = sorted(t.name for t in ours)
    assert names == ["ritmelli-feeder", "ritmelli-pump", "ritmelli-sound"]
    assert [(t.daemon, t.is_alive()) for t in ours] == [(True, False)] * 3
    assert realtime == ["enter", "undo"]


def test_a_dry_out_is_an_m1_line_and_a_log_that_fails_holds_back_no_event(
    text: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    began, kept = time.time(), tmp_path / "m1.jsonl"
    for log in (kept, tmp_path / "gone" / "m1.jsonl"):
        heard, tape = Heard(), opener(Tape(music(0.5), None))
        sound = Sound(reading(text, 0)[0], tape, Realtime(), heard, log)
        sound.start()
        assert heard.wait(DryOut, 2)
        sound.feed(Feed(1, "a.webm", 0.0))
        sound.send(Load(7, 0, 1, 0.0))
        assert heard.wait(Started, 1)
        sound.stop()
    lines = [json.loads(line) for line in kept.read_text("utf-8").splitlines()]
    assert {(line.pop("event"), began <= line.pop("time")) for line in lines} == {
        ("DryOut", True)
    }
    assert {(*line, line["readers"]) for line in lines} == {
        ("at", "lap_ms", "state", "readers", "level_db", 1)
    }
    assert capsys.readouterr().err.count("the m1 log failed") == 1


def test_stop_waits_1_s_for_a_pump_stuck_in_on_event(text: str) -> None:
    entered, release = threading.Event(), threading.Event()

    def stuck(event: AudioEvent) -> None:
        entered.set()
        release.wait(5)

    sound = Sound(reading(text, BLOCK)[0], opener(), Realtime(), stuck, None)
    sound.start()
    assert entered.wait(1)
    began = time.monotonic()
    sound.stop()
    took = time.monotonic() - began
    [pump] = [t for t in threading.enumerate() if t.name == "ritmelli-pump"]
    release.set()
    pump.join(1)
    assert took < 1.5


def test_the_mixer_of_the_sound_tells_its_state_and_publishes_each_block() -> None:
    deck, blocks = Deck(2), list[None]()
    mixer = Metered(deck, Levels(0.85), lambda: blocks.append(None))
    states = [mixer.state()]
    mixer.inbox.append(Load(7, 0, 1, 0.0))
    mixer.render()
    states.append(mixer.state())
    deck.put(1, music(0.5))
    deck.end(1, BLOCK)
    for _ in range(2):
        mixer.render()
        states.append(mixer.state())
    assert (states, len(blocks)) == (["silent", "loading", "playing", "silent"], 3)
