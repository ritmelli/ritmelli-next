import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.beat.golden_test import CLAP, SECONDS, hit, placed
from ritmelli.audio.beat.grid import measure, phase
from ritmelli.audio.messages import RATE

CLICK = hit(0.02, 200, 9000, 0.004)
KICK = hit(0.15, 150, 50, 0.05)
CLAPPED = hit(*CLAP)
BASS = hit(0.3, 55, 55, 1)
SOFT_BASS = hit(0.5, 55, 55, 1) * np.minimum(1, np.arange(RATE // 2) / (RATE // 20))
END = SECONDS - 0.5
PERIOD = 0.6


def times(
    bpm: float, beats: tuple[float, ...], cycle: float, start: float, end: float
) -> NDArray[np.float64]:
    starts = np.arange(start, end, cycle * 60 / bpm)
    found = np.concatenate([starts + beat * 60 / bpm for beat in beats])
    return found[found < end]


def stereo(x: NDArray[np.float64]) -> NDArray[np.float32]:
    mono = (0.5 * x).astype(np.float32)
    return np.stack((mono, mono), axis=1)


def _from_the_beat(seconds: float) -> float:
    return abs((seconds + PERIOD / 2) % PERIOD - PERIOD / 2)


def _kicks_under_offbeat_clicks_and_bass() -> NDArray[np.float32]:
    offbeat = times(100, (0.5,), 1, 0, END)
    kicks = 0.5 * placed(times(100, (0,), 1, 0, END), KICK)
    return stereo(placed(offbeat, CLICK) + kicks + 0.15 * placed(offbeat, BASS))


def test_a_tempo_that_changes_at_the_middle_is_not_firm() -> None:
    kicks = np.r_[times(200, (0,), 1, 0, 10), times(220, (0,), 1, 10, END)]
    grid = measure(stereo(placed(kicks, KICK)), RATE)
    assert (grid.firm, grid.reason) == (False, "halves_disagree")


def test_a_kick_on_every_half_beat_leaves_the_side_unknown() -> None:
    grid = measure(stereo(placed(times(200, (0,), 1, 0, END), KICK)), RATE)
    assert (grid.firm, grid.reason) == (False, "ambiguous_phase")


def test_the_low_band_puts_the_grid_on_a_soft_bass_off_the_offbeat_clicks() -> None:
    bass = placed(times(100, (0,), 1, 0, END), SOFT_BASS)
    clicks = placed(times(100, (0.5,), 1, 0, END), CLICK)
    grid = measure(stereo(bass + clicks), RATE)
    assert grid.firm
    assert _from_the_beat(grid.phase) < 0.05


def test_the_kick_without_the_held_bass_puts_a_short_phase_on_the_beat() -> None:
    x = _kicks_under_offbeat_clicks_and_bass()
    grid = measure(x, RATE)
    near = (grid.phase - 7) % grid.period
    found, score = phase(x[7 * RATE : 13 * RATE], RATE, grid.period, near)
    assert grid.firm
    assert _from_the_beat(grid.phase) < 0.05
    assert abs(found - near) < 0.01
    assert round(score, 2) == 13.79


def test_the_short_phase_keeps_the_period_it_is_given() -> None:
    short = _kicks_under_offbeat_clicks_and_bass()[7 * RATE : 13 * RATE]
    at, score = phase(short, RATE, PERIOD, 0.2)
    earlier, lower = phase(short, RATE, 1.01 * PERIOD, 0.2)
    assert at - earlier > 0.02
    assert lower < 0.7 * score
