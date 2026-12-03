from itertools import pairwise

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.voice_changer.loudness_match import LoudnessMatch
from ritmelli.audio.voice_changer.tuning import BATCH

PERIOD = np.sin(2 * np.pi * np.arange(48) / 48).astype(np.float32)


def tone(amplitude: float, seconds: float) -> NDArray[np.float32]:
    return np.tile((amplitude * PERIOD).astype(np.float32), round(seconds * 1000))


def gains(
    raw: NDArray[np.float32], converted: NDArray[np.float32]
) -> NDArray[np.float32]:
    match = LoudnessMatch()
    out: list[NDArray[np.float32]] = []
    for start in range(0, len(converted), int(BATCH)):
        match.hear(raw[start : start + int(BATCH)])
        out.append(match.gain(converted[start : start + int(BATCH)]))
    return np.concatenate(out)


def center(block: int) -> int:
    return 480 * block + 240


def db(gain: NDArray[np.float32]) -> list[float]:
    return (20 * np.log10(gain.astype(np.float64))).tolist()


def test_the_gain_starts_at_0_db_and_falls_to_24_db_under_a_quiet_speaker() -> None:
    gain = gains(tone(0.01, 1.6), tone(0.5, 1.6))
    assert gain.dtype == np.float32
    assert db(gain[[0, 240, -1]]) == pytest.approx([-4.8, -9.6, -24.0])


def test_the_gain_rises_to_12_db_and_glides_down_over_the_ceiling() -> None:
    converted = np.concatenate([tone(0.01, 1.6), tone(0.3, 0.32)])
    gain = gains(tone(0.5, 1.92), converted)
    assert db(gain[[center(159)]]) == pytest.approx([12.0])
    assert gain[center(160)] * 0.3 > 0.9


def test_the_gain_climbs_to_the_ceiling_and_a_peak_over_it_cuts_its_block() -> None:
    converted = tone(0.3, 3.2)
    converted[center(250)] = 0.6
    gain = gains(tone(1.0, 3.2), converted)
    climb = db(gain[[center(block) for block in range(30, 40)]])
    assert all(low < high for low, high in pairwise(climb))
    assert gain[center(249)] * 0.3 == pytest.approx(0.89)
    assert gain[center(250)] * 0.6 == pytest.approx(0.89)
    before, cut, after = db(gain[[center(249), center(250), center(251)]])
    assert after == pytest.approx(cut + 0.4 * (before - cut))


def test_a_quiet_converted_voice_under_a_loud_speaker_stays_at_0_db_at_most() -> None:
    gain = gains(tone(0.5, 1.6), tone(np.sqrt(5e-6), 1.6))
    assert gain.max() == 1.0
    assert gain[-1] == 1.0


def test_the_speaker_reaches_the_gain_0_3_s_later_as_a_mean_of_2_blocks() -> None:
    converted = tone(0.1, 3.2)
    raw = converted.copy()
    raw[480 * 192 :] *= 2
    gain = gains(raw, converted)
    assert gain[[center(221), center(222)]].tolist() == pytest.approx([1.0, 2.5**0.2])
