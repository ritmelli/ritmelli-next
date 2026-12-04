import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.beat.golden_test import placed
from ritmelli.audio.beat.grid import measure
from ritmelli.audio.beat.grid_test import CLAPPED, CLICK, END, KICK, stereo, times
from ritmelli.audio.messages import RATE


def _three_three_two(bpm: float) -> NDArray[np.float64]:
    return placed(times(bpm, (0, 0.75, 1.5), 2, 0, END), KICK)


def test_the_snare_on_2_and_4_takes_a_3_3_2_back_from_4_3_of_its_tempo() -> None:
    claps = placed(times(96, (1, 3), 4, 0, END), CLAPPED)
    grid = measure(stereo(_three_three_two(96) + 0.15 * claps), RATE)
    bare = measure(stereo(_three_three_two(96)), RATE)
    assert (grid.firm, round(grid.bpm, 1)) == (True, 96.0)
    assert (bare.firm, round(bare.bpm, 1), bare.reason) == (False, 96.0, "weak_beat")


@pytest.mark.parametrize(
    ("intro", "claps_from", "found"),
    [
        (0.1, 0, (True, 80, None)),
        (0.2, 0, (False, 120, "guesses_disagree")),
        (0.1, 10, (False, 120, "guesses_disagree")),
    ],
)
def test_the_snare_breaks_a_tie_of_the_guesses_when_both_halves_have_it(
    intro: float, claps_from: float, found: tuple[bool, int, str | None]
) -> None:
    tresillo = times(120, (0, 1.5, 3), 4, 8, END)
    x = placed(tresillo, KICK) + 0.3 * placed(tresillo, CLICK)
    x += intro * placed(times(120, (0,), 1, 0, 8), CLICK)
    x += 0.15 * placed(times(80, (0,), 1, claps_from, END), CLAPPED)
    grid = measure(stereo(x), RATE)
    assert (grid.firm, round(grid.bpm), grid.reason) == found


def test_a_snare_on_2_and_4_in_one_half_only_swaps_no_tempo() -> None:
    claps = placed(times(86, (1, 3), 4, 0, 10), CLAPPED)
    late = placed(times(86, (0,), 1.5, 10, END), CLAPPED)
    grid = measure(stereo(_three_three_two(86) + 0.15 * claps + 0.05 * late), RATE)
    assert (grid.firm, round(grid.bpm, 1)) == (False, 114.7)
    assert grid.reason == "snare_disagrees"


def test_a_snare_on_each_beat_of_a_3_3_2_leaves_the_grid_unsure() -> None:
    claps = placed(times(86, (0,), 1, 0, END), CLAPPED)
    grid = measure(stereo(_three_three_two(86) + 0.1 * claps), RATE)
    assert (grid.firm, round(grid.bpm, 1)) == (False, 114.7)
    assert grid.reason == "snare_disagrees"
