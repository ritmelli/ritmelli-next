import pytest

from ritmelli.audio.transition.beats import (
    last_beat,
    phase_excerpt_start,
    ramp_out,
    ratio,
    speed_out,
)
from ritmelli.audio.transition.golden_test import replayed


def test_the_next_track_runs_at_half_or_double_its_tempo_when_that_is_nearer() -> None:
    assert ratio(0.857, 0.4285) == 1.0
    assert ratio(0.4285, 0.857) == 1.0


def test_a_tail_of_3_s_at_most_is_left_behind_in_a_hard_ending() -> None:
    assert last_beat(0.0, 0.5, 0.0, 10.0, 7.0) == 14
    assert last_beat(0.0, 0.5, 0.0, 10.5, 7.0) == 21


def test_the_next_track_comes_in_1_s_before_the_end_of_the_sound_at_most() -> None:
    assert last_beat(0.0, 0.5, 1.5, 7.0, 7.0) == 15


def test_the_outgoing_track_changes_its_speed_by_2_percent_at_most() -> None:
    assert speed_out(1.05 / 1.019) == pytest.approx(1.019)
    assert speed_out(0.95 / 0.981) == pytest.approx(0.981)
    assert speed_out(1.05 / 1.021) is None
    assert speed_out(0.95 / 0.979) is None


def test_the_speed_and_the_ramp_of_the_outgoing_track_give_what_v0_7_0_gave() -> None:
    counted = replayed(
        {
            "velocity_out": speed_out,
            "ramp_out": ramp_out,
            "phase_excerpt_start": phase_excerpt_start,
        }
    )
    assert counted == {"velocity_out": 4, "ramp_out": 3, "phase_excerpt_start": 3}
