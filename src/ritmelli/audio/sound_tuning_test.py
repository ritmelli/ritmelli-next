import threading
from collections.abc import Callable
from pathlib import Path

import pytest

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.core.meters import Levels
from ritmelli.audio.device import Memory
from ritmelli.audio.feeder import Feed
from ritmelli.audio.feeder_test import Tape, music, opener
from ritmelli.audio.lap_test import no_dll
from ritmelli.audio.messages import BLOCK, Ended, Load, MusicGain, RingFailed, Started
from ritmelli.audio.ring import Ring
from ritmelli.audio.sound import Metered, Sound
from ritmelli.audio.sound_test import Heard, Realtime, drawer


def broken() -> tuple[Ring, Callable[[], None]] | None:
    raise ValueError("the ring has magic 0x0")


def test_the_pump_waits_1_15_s_the_stop_1_s_and_the_laps_keep_200_buckets(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    waits: list[float | None] = []
    joins: list[float | None] = []

    class Paced(threading.Event):
        def wait(self, timeout: float | None = None) -> bool:
            waits.append(timeout)
            return len(waits) > 1 and super().wait()

    class Joined(threading.Thread):
        def join(self, timeout: float | None = None) -> None:
            joins.append(timeout)
            super().join(timeout)

    monkeypatch.setattr("ritmelli.audio.sound.Event", Paced)
    monkeypatch.setattr("ritmelli.audio.sound.Thread", Joined)
    sound = Sound(
        lambda: None, no_dll, opener(), drawer(), 12000, Realtime(), Heard(), None, None
    )
    sound.laps.add(0.25)
    laps = (len(sound.laps.counts), int(sound.laps.counts[199]), sound.laps.max_ms)
    sound.start()
    sound.stop()
    assert (waits, joins, laps) == ([1 / 15, 1 / 15], [1.0] * 6, (200, 1, 250.0))


def test_a_block_with_no_new_sound_keeps_0_85_of_the_meter() -> None:
    heard, tape, memory = Heard(), opener(Tape(music(0.5), None)), Memory()
    memory.voices.extend(music(0.25)[:, 0] for _ in range(3))
    sound = Sound(broken, no_dll, tape, drawer(), 12000, Realtime(), heard, None, None)
    sound.use(memory, 0)
    sound.start()
    sound.send(MusicGain(1.0))
    sound.feed(0, Feed(1, "a.webm", 0.0, False, False))
    sound.send(Load(7, 0, 1, 0.0))
    assert heard.wait(Ended, 1)
    meter = sound.meter()
    sound.stop()
    [started] = [event for event, _ in heard if isinstance(event, Started)]
    assert meter is not None and (meter.seconds, meter.ring) == (0.01, False)
    blocks = (meter.frame - started.frame) // BLOCK - 1
    first = 0.5 * ((BLOCK - 96) / BLOCK) ** 0.5
    assert meter.track == pytest.approx(first * 0.85**blocks)
    assert meter.mic == pytest.approx(0.25 * 0.85 ** (meter.frame // BLOCK - 3))


def test_the_m1_log_starts_again_past_1_mib_before_a_line(tmp_path: Path) -> None:
    for size, turned in [(1048577, True), (1048576, False)]:
        log = tmp_path / f"{size}.jsonl"
        log.write_bytes(b"\n" * size)
        heard = Heard()
        sound = Sound(
            broken, no_dll, opener(), drawer(), 12000, Realtime(), heard, log, None
        )
        sound.start()
        assert heard.wait(RingFailed, 1)
        sound.stop()
        assert Path(f"{log}.previous").exists() == turned


def test_the_mixer_of_the_sound_plays_a_splice_of_up_to_8000_blocks() -> None:
    assert Metered([Deck(2)], Levels(0.85), {}, lambda: None).splice.capacity == 8000
