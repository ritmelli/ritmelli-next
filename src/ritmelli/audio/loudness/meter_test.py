import numpy as np
import pytest
from numpy.typing import NDArray
from scipy import signal

from ritmelli.audio.loudness.meter import K_WEIGHTING, Loudness, gain_db


def tone(seconds: float, amplitude: float) -> NDArray[np.float32]:
    times = np.arange(round(seconds * 48000)) / 48000
    wave = amplitude * np.sin(2 * np.pi * 997 * times)
    return np.repeat(wave[:, None], 2, axis=1).astype(np.float32)


def heard(*parts: NDArray[np.float32]) -> Loudness:
    audio = np.concatenate(parts)
    loudness = Loudness()
    for start in range(0, len(audio), 480):
        loudness.hear(audio[start : start + 480])
    return loudness


def bs_1770(audio: NDArray[np.float32]) -> float:
    weighted = signal.sosfilt(K_WEIGHTING, audio.astype(np.float64), axis=0)
    power = np.sum(weighted * weighted, axis=1)
    windows = range(0, len(power) - 19199, 4800)
    blocks = np.array([np.mean(power[start : start + 19200]) for start in windows])
    with np.errstate(divide="ignore"):
        level = -0.691 + 10 * np.log10(blocks)
    gated = blocks[level > -70]
    relative = -0.691 + 10 * np.log10(np.mean(gated)) - 10
    kept = gated[-0.691 + 10 * np.log10(gated) > relative]
    return float(-0.691 + 10 * np.log10(np.mean(kept)))


def test_a_997_hz_sine_reads_its_own_level_and_an_empty_block_changes_nothing() -> None:
    loudness = Loudness()
    for block in np.split(tone(3.0, 0.5), 300):
        loudness.hear(block)
        loudness.hear(block[:0])
    assert loudness.lufs() == pytest.approx(-6.0206, abs=0.001)
    assert loudness.seconds == 3.0


def test_pink_noise_in_blocks_reads_as_bs_1770_reads_the_whole_signal() -> None:
    noise = np.random.default_rng(1770).standard_normal((288000, 2))
    white = np.fft.rfft(noise, axis=0)
    shaped = white / np.sqrt(np.arange(1, len(white) + 1))[:, None]
    pink = np.fft.irfft(shaped, axis=0)
    pink *= 0.25 / np.max(np.abs(pink))
    pink[144000:192000] = 0.0
    pink[192000:] *= 0.3
    audio = pink.astype(np.float32)
    assert heard(audio).lufs() == pytest.approx(bs_1770(audio), abs=1e-6)


def test_the_gates_drop_what_is_under_minus_70_lufs_or_10_lu_under_the_rest() -> None:
    loud, silent = tone(3.0, 0.5), np.zeros((48000, 2), np.float32)
    quiet = tone(1.0, 0.5 * 10 ** (-11.25 / 20))
    assert heard(tone(1.0, 10 ** (-69.5 / 20))).lufs() == pytest.approx(-69.5, abs=0.01)
    assert heard(tone(1.0, 10 ** (-70.5 / 20))).lufs() is None
    with_quiet, with_silence = heard(loud, quiet).lufs(), heard(loud, silent).lufs()
    assert with_quiet == pytest.approx(with_silence, abs=0.05)


def test_the_gain_rises_to_9_db_at_most_and_falls_with_no_floor() -> None:
    assert [gain_db(-30.0), gain_db(-1.0)] == [9.0, -10.0]
