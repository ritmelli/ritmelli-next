import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.core.limiter import Limiter
from ritmelli.audio.messages import BLOCK, CHANNELS, RATE


def sine(peak: float, blocks: int) -> NDArray[np.float32]:
    wave = peak * np.sin(2 * np.pi * 220 * np.arange(blocks * BLOCK) / RATE)
    return np.repeat(wave, CHANNELS).reshape(-1, CHANNELS).astype(np.float32)


def through(limiter: Limiter, music: NDArray[np.float32], raw: NDArray[np.float32]):
    out = music.copy()
    blocks, raws = out.reshape(-1, BLOCK, CHANNELS), raw.reshape(-1, BLOCK, CHANNELS)
    for block, before in zip(blocks, raws, strict=True):
        limiter.limit(block, before)
    return out


def late(music: NDArray[np.float32]) -> NDArray[np.float32]:
    return np.concatenate([np.zeros((96, CHANNELS), np.float32), music[:-96]])


def test_what_a_gain_lifts_past_0_dbfs_is_cut_to_0_dbfs_and_no_lower() -> None:
    raw = sine(0.75, 8)
    raw[BLOCK + 400] = raw[3 * BLOCK + 479] = 0.9
    out = through(Limiter(96, 0.15), raw * 2, raw)
    assert float(np.abs(out).max()) == 1.0
    assert [float(out[s + 96, 0]) for s in (BLOCK + 400, 3 * BLOCK + 479)] == [1.0, 1.0]


def test_music_with_no_gain_passes_96_frames_late_also_past_0_dbfs() -> None:
    music = np.concatenate([sine(1.5, 3), sine(0.1, 2), np.zeros((BLOCK, CHANNELS))])
    music = music.astype(np.float32)
    assert (through(Limiter(96, 0.15), music, music) == late(music)).all()


def test_a_cut_asks_in_float32_as_v0_7_0_so_1_7_sounds_a_step_under_0_dbfs() -> None:
    raw = np.full((3 * BLOCK, CHANNELS), 0.85, np.float32)
    out = through(Limiter(96, 0.15), raw * 2, raw)
    assert (out[-BLOCK:] == np.nextafter(np.float32(1.0), np.float32(0.0))).all()


def test_after_a_clear_nothing_held_sounds_and_no_cut_goes_on() -> None:
    limiter, raw = Limiter(96, 0.15), sine(0.75, 2)
    raw[BLOCK + 470] = 0.9
    through(limiter, raw * 2, raw)
    limiter.clear()
    quiet = sine(0.25, 2)
    quiet[BLOCK + 300] = 0.9
    heard = through(limiter, quiet * 2, quiet)[: BLOCK + 300]
    assert (heard == late(quiet * 2)[: BLOCK + 300]).all()
