from typing import Any

import pytest

from ritmelli.audio.beat import grid
from ritmelli.audio.core.splice import Splice
from ritmelli.audio.feeder import Kept
from ritmelli.audio.transition.beat_plan_test import CLICKS, decoded, music, tone
from ritmelli.audio.transition.beat_plan_test import no_rubber_band as no_rubber_band
from ritmelli.audio.transition.fade_plan_test import NEXT, OUT, faded
from ritmelli.audio.transition.planner import Planned, plan
from ritmelli.audio.transition.planner_test import GENERATION, kept

SLOW = decoded(faded(music(46.0, 100.0, 0.5, 0.1, CLICKS), 30.5, 1.4))
DROP = 3048


def kept_from(block: int) -> Kept:
    return kept(0.0, block, SLOW.blocks[block:])


@pytest.mark.parametrize(
    ("out", "into", "made"),
    [
        (OUT, decoded(tone(40.0, 0.1)), (False, "unsteady_start")),
        (OUT, decoded(music(40.0, 110.0, 0.1, 0.1, CLICKS)), (False, "far_tempos")),
        (OUT, NEXT._replace(blocks=NEXT.blocks[:2000]), (False, "short_start")),
        (kept_from(DROP - 399), NEXT, (False, "short_end")),
        (kept_from(DROP - 400), NEXT, (True, None)),
    ],
)
def test_a_fade_out_crosses_on_the_beat_only_when_its_beat_can_be_used(
    out: Kept, into: Kept, made: tuple[bool, str | None]
) -> None:
    planned = plan(out, 0.0, into, 0.0, Splice(3000), GENERATION, None)
    assert isinstance(planned, Planned)
    assert (planned.plan.beat, planned.plan.reason) == made


def test_a_fade_out_crosses_by_volume_when_either_comb_lands_under_3(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    scores = [3.0, 2.99, 2.99, 3.0]

    def scored(*args: Any) -> tuple[float, float]:
        return grid.phase(*args)[0], scores.pop()

    monkeypatch.setattr("ritmelli.audio.transition.beat_plan.phase", scored)
    reasons: list[str | None] = []
    for _ in range(2):
        planned = plan(OUT, 0.0, NEXT, 0.0, Splice(3000), GENERATION, None)
        assert isinstance(planned, Planned)
        reasons.append(planned.plan.reason)
    assert reasons == ["no_phase", "no_phase"] and not scores
