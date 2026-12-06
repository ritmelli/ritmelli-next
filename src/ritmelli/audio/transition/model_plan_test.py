from typing import override

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.beat.downbeat import Downbeat, Times
from ritmelli.audio.beat.downbeat_test import Echo
from ritmelli.audio.core.splice import Splice
from ritmelli.audio.messages import RATE
from ritmelli.audio.transition.beat_plan_test import NEXT, decoded, tone
from ritmelli.audio.transition.beat_plan_test import no_rubber_band as no_rubber_band
from ritmelli.audio.transition.fade_plan_test import faded
from ritmelli.audio.transition.planner import Planned, plan
from ritmelli.audio.transition.planner_test import GENERATION, kept


class Beats(Downbeat):
    def __init__(self, period: float, first: float) -> None:
        super().__init__(Echo(tagged=False))
        self.period, self.first = period, first
        self.heard = list[tuple[int, ...]]()

    @override
    def beats(self, x: NDArray[np.float32], rate: int) -> tuple[Times, Times]:
        self.heard.append(x.shape)
        return np.arange(self.first, len(x) / rate, self.period), np.zeros(0)


HUM = decoded(tone(36.48, 0.1), np.zeros(RATE))
FADED = decoded(faded(tone(48.0, 0.1), 30.5, 1.5))
DROP = 3048


def test_the_model_gives_the_grid_and_the_beat_where_the_onsets_give_none() -> None:
    planned = plan(
        HUM, 0.0, NEXT, 0.0, Splice(3600), GENERATION, downbeat=Beats(0.6, 0.1)
    )
    assert isinstance(planned, Planned)
    p = planned.plan
    assert p.grid_out and p.grid_in
    going, coming = p.grid_out, p.grid_in
    found = (going.bpm, going.phase % going.period, coming.bpm, coming.phase)
    assert found == pytest.approx((100, 0.342, 103, 0.064), abs=0.01)


@pytest.mark.parametrize(("blocks", "reason"), [(1200, None), (1199, "unsteady_end")])
def test_under_a_fade_out_the_model_hears_the_12_s_or_more_before_the_drop(
    blocks: int, reason: str | None
) -> None:
    out = kept(0.0, DROP - blocks, FADED.blocks[DROP - blocks :])
    into = decoded(tone(40.0, 0.1))
    planned = plan(
        out, 0.0, into, 0.0, Splice(3600), GENERATION, downbeat=Beats(0.8, 0.5)
    )
    assert isinstance(planned, Planned)
    assert (planned.plan.beat, planned.plan.reason) == (reason is None, reason)
