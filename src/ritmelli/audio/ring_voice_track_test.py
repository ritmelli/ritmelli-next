import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.lap_test import Fake
from ritmelli.audio.lap_voice_test import Bench
from ritmelli.audio.messages import BLOCK, Preset


def blocks(count: int, level: float) -> NDArray[np.float32]:
    return np.full(count * BLOCK, level, np.float32)


def with_the_voice_track_alive() -> tuple[Fake, Bench]:
    ring = Fake()
    ring.hz, ring.voice_track_lives = 48000, True
    return ring, Bench(ring)


def test_the_headphones_hear_an_alive_voice_track_not_the_raw_or_effect_voice() -> None:
    ring, bench = with_the_voice_track_alive()
    bench.inbox.append(Preset(token=1, data=b"fx", app=b""))
    ring.answer = (2, 0)
    ring.spoken = (blocks(1, 0.25),)
    bench.lap.run(0.0)
    ring.fx_spoken = (blocks(1, 0.75),)
    bench.lap.run(1.0)
    ring.voice_track_spoken = blocks(12, 0.5)
    bench.lap.run(2.0)
    assert bench.heard() == [0.5]


def test_a_dead_voice_track_gives_the_raw_voice_and_drops_what_it_wrote_dead() -> None:
    ring, bench = with_the_voice_track_alive()
    ring.spoken = (blocks(1, 0.25),)
    bench.lap.run(0.0)
    ring.spoken, ring.voice_track_lives = (blocks(1, 0.5),), False
    ring.voice_track_spoken = blocks(1, 0.9)
    bench.lap.run(1.0)
    ring.voice_track_lives = True
    ring.voice_track_spoken = np.concatenate(
        (ring.voice_track_spoken, blocks(12, 0.75))
    )
    bench.lap.run(2.0)
    assert bench.heard() == [0.5, 0.75]


def test_with_the_voice_track_alive_a_dry_queue_waits_again_for_12_blocks() -> None:
    ring, bench = with_the_voice_track_alive()
    for now, count in enumerate([11, 1] + [0] * 12 + [11]):
        ring.voice_track_spoken = blocks(count, 0.5)
        bench.lap.run(float(now))
    played = [bool(block.any()) for block in bench.device.blocks]
    assert played == [False] + [True] * 12 + [False, False]


def test_a_whole_voice_track_read_keeps_its_newest_32_blocks_and_the_rest() -> None:
    ring, bench = with_the_voice_track_alive()
    ring.voice_track_spoken = blocks(32, -0.5)
    bench.lap.run(0.0)
    whole = (np.arange(16384) / 16384).astype(np.float32)
    ring.voice_track_spoken = whole
    for now in range(1, 33):
        bench.lap.run(float(now))
    ring.voice_track_spoken = blocks(1, 0.25)[64:]
    bench.lap.run(33.0)
    heard = np.concatenate([block[:, 0] for block in bench.device.blocks])
    kept = (blocks(1, -0.5), whole[960:], blocks(1, 0.25)[64:])
    assert np.array_equal(heard, np.concatenate(kept))


def test_an_alive_voice_track_keeps_the_device_voice_out_until_the_ring_fails() -> None:
    ring, bench = with_the_voice_track_alive()
    bench.device.voices.extend(blocks(1, 0.5) for _ in range(12))
    bench.lap.run(0.0)
    ring.broken = True
    bench.lap.run(1.0)
    bench.device.voices.append(blocks(1, 0.25))
    bench.lap.run(1.5)
    assert bench.heard() == [0.25]


def test_before_a_ring_opens_no_voice_track_holds_the_device_voice_out() -> None:
    bench = Bench(None)
    bench.device.voices.append(blocks(1, 0.5))
    bench.lap.run(0.0)
    assert bench.heard() == [0.5]
