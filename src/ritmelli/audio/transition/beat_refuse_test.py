import numpy as np
import pytest

from ritmelli.audio.core.splice import Splice
from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import RATE
from ritmelli.audio.transition.beat_plan_test import (
    CLICKS,
    SECO,
    decoded,
    first_click,
    music,
    tone,
)
from ritmelli.audio.transition.planner import Planned, plan
from ritmelli.audio.transition.planner_test import GENERATION, played

SLOWER = decoded(music(36.48, 90, 0.5, 0.1, CLICKS), np.zeros(RATE))


@pytest.mark.parametrize(
    ("out", "bpm", "seconds", "reason"),
    [
        (decoded(tone(36.48, 0.1), np.zeros(RATE)), 103, 40, "unsteady_end"),
        (SECO, 5, 11.99, "short_start"),
        (SECO, 103, 0, "short_start"),
    ],
)
def test_a_hard_ending_crosses_by_volume_when_the_beat_cannot_be_used(
    out: Kept, bpm: float, seconds: float, reason: str
) -> None:
    into = decoded(music(seconds, bpm, 0.1, 0.1, CLICKS))
    planned = plan(out, 0.0, into, 0.0, Splice(25), GENERATION)
    made = planned.plan if isinstance(planned, Planned) else planned
    assert (made.beat, made.reason) == (False, reason)


def test_with_far_tempos_the_next_track_lands_on_the_beat_at_its_own_tempo() -> None:
    into, splice = decoded(music(70, 95, 0.1, 0.1, CLICKS)), Splice(3600)
    planned = plan(SLOWER, -1000.0, into, 0.0, splice, GENERATION)
    assert isinstance(planned, Planned) and planned.in_from_block == 1186
    p = planned.plan
    assert (p.beat, p.speed, p.held) == (True, 1.0, 0.0)
    assert p.grid_in is not None and p.grid_in.bpm == pytest.approx(95, abs=0.5)
    audio, _ = played(splice)
    click = first_click(planned.at_block, audio)
    assert click == pytest.approx(35.833, abs=0.005)
    own = first_click(0, np.concatenate(into.blocks)[:, 0])
    assert click == pytest.approx(p.at - p.start + own, abs=1 / RATE)


def test_a_next_track_too_short_to_stretch_lands_on_the_beat_at_its_own_tempo() -> None:
    into, splice = decoded(music(20, 103, 0.1, 0.1, CLICKS)), Splice(3600)
    planned = plan(SECO, -1000.0, into, 0.0, splice, GENERATION)
    assert isinstance(planned, Planned)
    p = planned.plan
    assert (p.beat, p.speed, p.held) == (True, 1.0, 0.0)
    audio, _ = played(splice)
    click = first_click(planned.at_block, audio)
    assert click == pytest.approx(35.9, abs=0.005)
    own = first_click(0, np.concatenate(into.blocks)[:, 0])
    assert click == pytest.approx(p.at - p.start + own, abs=1 / RATE)


def test_a_next_track_with_no_steady_beat_near_the_tempo_is_not_stretched() -> None:
    halves = np.r_[music(10, 103, 0.1, 0.1, CLICKS), music(30, 77.25, 0.1, 0.1, CLICKS)]
    planned = plan(SECO, 0.0, decoded(halves), 0.0, Splice(3600), GENERATION)
    assert isinstance(planned, Planned)
    assert (planned.plan.beat, planned.plan.held) == (True, 0.0)
