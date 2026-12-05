import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.core.splice import Splice
from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import RATE
from ritmelli.audio.transition.beat_plan_test import (
    CLICKS,
    NEXT,
    SECO,
    TAIL,
    decoded,
    music,
)
from ritmelli.audio.transition.beat_plan_test import no_rubber_band as no_rubber_band
from ritmelli.audio.transition.fade_plan_test import heard
from ritmelli.audio.transition.planner import Planned, plan
from ritmelli.audio.transition.planner_test import GENERATION, played

FIVE_MS = RATE // 200


def rms(x: NDArray[np.float32]) -> float:
    return float(np.sqrt(np.mean(x * x)))


@pytest.mark.parametrize(("out", "fall"), [(SECO, 0.5), (TAIL, 1.0)])
def test_a_next_track_with_more_than_0_35_s_before_its_first_beat_has_no_cut(
    out: Kept, fall: float
) -> None:
    into = decoded(music(40.0, 103.0, 0.5, 0.1, CLICKS))
    planned = plan(out, 0.0, into, 0.0, Splice(3600), GENERATION, None)
    assert isinstance(planned, Planned)
    assert (planned.plan.hold_out, planned.plan.fade_out) == (0.0, fall)


def test_the_track_on_air_closes_before_its_last_hit_and_echoes_its_last_beat() -> None:
    splice = Splice(3600)
    planned = plan(SECO, 0.0, NEXT, -1000.0, splice, GENERATION, None)
    assert isinstance(planned, Planned)
    a, p = played(splice)[0], planned.plan
    assert p.grid_in
    closed, every = round(p.fade_out * RATE), round(p.grid_in.period / p.speed * RATE)
    echo, size = closed + FIVE_MS, every - FIVE_MS
    assert not a[closed:echo].any() and not a[echo + 6 * every - FIVE_MS // 2 :].any()
    beats = np.stack([a[echo + n * every :][:size] for n in range(6)])
    assert beats == pytest.approx(beats[0] * 0.5 ** np.arange(6)[:, None], abs=1e-7)
    source = np.concatenate([block[:, 0] for block in SECO.blocks])
    hit = round(p.cross * RATE) + echo
    low = heard(beats[0], 55.0) / heard(source[hit - every : hit - FIVE_MS], 55.0)
    tone = heard(beats[0], 300.0)
    assert (low, tone / 0.1) == pytest.approx((0.0, 0.6 / (1 + 0.6**4)), abs=0.01)
    edges = [
        rms(edge) / tone * np.sqrt(2) for edge in (beats[0][:FIVE_MS], beats[0][-48:])
    ]
    assert edges[0] < 0.7 and edges[1] < 0.3
