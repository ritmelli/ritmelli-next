from collections.abc import Iterable

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.beat.downbeat import Downbeat
from ritmelli.audio.beat.downbeat_test import planted
from ritmelli.audio.beat.golden_test import placed
from ritmelli.audio.beat.grid_test import CLICK, END, KICK, stereo, times
from ritmelli.audio.beat.model_grid import model_grid, model_phase
from ritmelli.audio.messages import RATE

SWING = [10, 35, 70, 95, 130, 155, 190, 215, 250]


def model(beats: Iterable[int], downbeats: Iterable[int]) -> Downbeat:
    return planted(dict.fromkeys(beats, 1.0), dict.fromkeys(downbeats, 1.0))


def every(first: int, step: int, count: int) -> range:
    return range(first, first + step * count, step)


def silence(seconds: int) -> NDArray[np.float32]:
    return np.zeros((seconds * RATE, 2), np.float32)


def test_the_grid_is_the_line_of_the_beats_38_ms_early_on_the_first_downbeat() -> None:
    beats = every(10, 20, 8)
    close = 0.4 * placed(times(75, (0,), 1, 0.2, END), KICK)
    x = stereo(close + 0.5 * placed(times(75, (0,), 1, 0.6, END), KICK))
    on_downbeat = model_grid(model(beats, [30]), silence(4), RATE)
    on_first_beat = model_grid(model(beats, []), x, RATE)
    assert on_downbeat is not None and on_first_beat is not None
    assert on_downbeat[:3] == pytest.approx((75.0, 0.8, 0.562))
    assert on_first_beat[:3] == pytest.approx((75.0, 0.8, 0.162))
    assert on_downbeat[3:] == on_first_beat[3:] == (True, None)


def test_a_missed_beat_counts_twice_and_a_stray_one_not_at_all() -> None:
    beats = [frame for frame in every(10, 30, 12) if frame != 160]
    grid = model_grid(model(beats, []), silence(7), RATE)
    stray = model_grid(model([*every(10, 30, 12), 345], []), silence(8), RATE)
    assert grid is not None and stray is not None
    assert grid[:3] == pytest.approx((100.0, 0.6, 0.162))
    step = 0.6 + 3 / 1010
    assert stray[:3] == pytest.approx((60 / step, step, 0.162 - 1 / 101))


def test_seven_beats_or_beats_off_the_median_give_no_grid() -> None:
    seven = model_grid(model(every(10, 30, 7), []), silence(5), RATE)
    swing = model_grid(model(SWING, []), silence(6), RATE)
    assert (seven, swing) == (None, None)


def test_the_kick_moves_the_grid_off_the_beats_of_the_model_to_its_side() -> None:
    clicks, kicks = times(100, (0.5,), 1, 0.14, END), times(100, (0,), 1, 0.14, END)
    x = stereo(placed(clicks, CLICK) + 0.5 * placed(kicks, KICK))
    grid = model_grid(model(every(22, 30, 32), []), x, RATE)
    assert grid is not None
    assert grid[:3] == pytest.approx((100.0, 0.6, 0.102))


def test_the_phase_is_the_median_of_the_beats_near_the_long_grid() -> None:
    near = model_phase(model(every(10, 30, 5), []), silence(3), RATE, 0.6, 0.15)
    drifting = model_phase(model(every(10, 25, 6), []), silence(3), RATE, 0.6, 0.192)
    assert (near, drifting) == pytest.approx((0.162, 0.162))


def test_no_phase_on_the_offbeat_or_from_four_beats() -> None:
    offbeat = model_phase(model(every(10, 30, 5), []), silence(3), RATE, 0.6, 0.45)
    four = model_phase(model(every(10, 30, 4), []), silence(3), RATE, 0.6, 0.15)
    assert (offbeat, four) == (None, None)
