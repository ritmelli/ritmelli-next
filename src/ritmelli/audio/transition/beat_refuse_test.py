import numpy as np
import pytest

from ritmelli.audio.core.splice import Splice
from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import RATE
from ritmelli.audio.transition.beat_plan_test import CLICKS, SECO, decoded, music, tone
from ritmelli.audio.transition.planner import Planned, plan
from ritmelli.audio.transition.planner_test import GENERATION

SLOWER = decoded(music(36.48, 90, 0.5, 0.1, CLICKS), np.zeros(RATE))
TONE = decoded(tone(36.48, 0.1), np.zeros(RATE))


@pytest.mark.parametrize(
    ("out", "bpm", "seconds", "reason"),
    [
        (SLOWER, 110, 40, "far_tempos"),
        (TONE, 103, 40, "unsteady_end"),
        (SECO, 103, 11.99, "short_start"),
        (SECO, 103, 20, "short_start"),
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
