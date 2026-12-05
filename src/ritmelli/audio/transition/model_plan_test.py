from typing import override

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.beat.downbeat import Downbeat, Times
from ritmelli.audio.beat.downbeat_test import Echo
from ritmelli.audio.core.splice import Splice
from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import RATE
from ritmelli.audio.transition.beat_plan_test import (
    CLICKS,
    NEXT,
    SECO,
    decoded,
    music,
    tone,
)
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


@pytest.mark.parametrize(
    ("out", "into", "period", "grids"),
    [
        (HUM, NEXT, 0.6, (100, 0.342, 103, 0.064)),
        (SECO, decoded(tone(40.0, 0.1)), 0.6, (100, 0.46, 100, 0.062)),
    ],
)
def test_the_model_gives_the_grid_and_the_beat_where_the_onsets_give_none(
    out: Kept, into: Kept, period: float, grids: tuple[float, ...]
) -> None:
    planned = plan(
        out, 0.0, into, 0.0, Splice(3600), GENERATION, downbeat=Beats(period, 0.1)
    )
    assert isinstance(planned, Planned)
    p = planned.plan
    assert p.beat and p.reason is None and p.grid_out and p.grid_in
    going, coming = p.grid_out, p.grid_in
    found = (going.bpm, going.phase % going.period, coming.bpm, coming.phase)
    assert found == pytest.approx(grids, abs=0.01)


@pytest.mark.parametrize(("blocks", "reason"), [(1200, None), (1199, "unsteady_end")])
def test_under_a_fade_out_the_model_hears_the_12_s_or_more_before_the_drop(
    blocks: int, reason: str | None
) -> None:
    out = kept(0.0, DROP - blocks, FADED.blocks[DROP - blocks :])
    into = decoded(music(40.0, 76.0, 0.1, 0.1, CLICKS))
    planned = plan(
        out, 0.0, into, 0.0, Splice(3600), GENERATION, downbeat=Beats(0.8, 0.5)
    )
    assert isinstance(planned, Planned)
    assert (planned.plan.beat, planned.plan.reason) == (reason is None, reason)


def test_a_model_beat_off_the_grid_is_no_phase(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("ritmelli.audio.transition.beat_plan.COMB_MIN", 99.0)
    planned = plan(
        SECO, 0.0, NEXT, 0.0, Splice(3600), GENERATION, downbeat=Beats(0.6, 0.52)
    )
    assert isinstance(planned, Planned) and planned.plan.reason == "no_phase"
