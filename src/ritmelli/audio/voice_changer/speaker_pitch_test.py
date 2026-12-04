import math

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.voice_changer.speaker_pitch import (
    PitchMeasure,
    hz_or_none,
    semitone_shift,
)


def pitches(hz: float, count: int) -> NDArray[np.float32]:
    return np.full(count, hz, np.float32)


def test_800_pitched_frames_fill_the_measure_and_more_keep_it_full() -> None:
    measure = PitchMeasure(220.0)
    assert measure.add(pitches(150.0, 400)) == 0.5
    assert measure.add(pitches(150.0, 400)) == 1.0
    assert measure.add(pitches(150.0, 8)) == 1.0


def test_frames_with_no_pitch_move_no_progress() -> None:
    measure = PitchMeasure(220.0)
    assert measure.add(pitches(0.0, 800)) == 0.0
    assert measure.add(np.array([0.0, 150.0, 0.0, 150.0], np.float32)) == 2 / 800


def test_the_speaker_pitch_is_the_20th_percentile_in_float32_and_its_shift() -> None:
    measure = PitchMeasure(220.0)
    measure.add(np.repeat(np.arange(100, 200, dtype=np.float32), 8))
    shift = pytest.approx(12 * math.log2(220 / 119.8))
    assert measure.done() == (float(np.float32(119.8)), shift)


def test_the_shift_stops_at_24_semitones_up_and_down() -> None:
    assert semitone_shift(1000.0, 50.0) == 24.0
    assert semitone_shift(50.0, 1000.0) == -24.0


def test_a_speaker_pitch_of_30_hz_gives_none_and_the_measure_starts_over() -> None:
    measure = PitchMeasure(220.0)
    measure.add(pitches(30.0, 800))
    assert measure.done() is None
    assert measure.add(pitches(110.0, 400)) == 0.5


def test_hz_or_none_takes_a_number_or_a_text_from_50_to_1000_hz() -> None:
    values = ["abc", None, 49.9, 50, 1000.0, 1000.1, "110"]
    hz = [None, None, None, 50.0, 1000.0, None, 110.0]
    assert [hz_or_none(value) for value in values] == hz
