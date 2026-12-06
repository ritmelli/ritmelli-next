import math
from collections.abc import Callable
from dataclasses import replace

import pytest

from ritmelli.audio.core.deck_test import block
from ritmelli.audio.core.splice import Splice
from ritmelli.audio.transition.handover import Handover
from ritmelli.audio.transition.planner import Planned, plan, refused
from ritmelli.audio.transition.planner_test import GENERATION, HARD, B, kept, volume
from ritmelli.audio.transition.render import Bend, Draft, unstretched
from ritmelli.audio.transition.render_test import BEND, LABELS


@pytest.mark.parametrize(("capacity", "length"), [(24, 76), (25, 75)])
def test_a_splice_past_its_capacity_or_past_the_kept_b_is_refused_unwritten(
    capacity: int, length: int
) -> None:
    splice = Splice(capacity)
    for index in range(capacity):
        splice.write(index, block(1.0), 0.0)
    result = plan(HARD, 0.0, kept(0.0, 0, B.blocks[:length]), 0.0, splice, GENERATION)
    assert (None if isinstance(result, Planned) else result.reason) == "short_start"
    splice.seal(GENERATION + 1, capacity)
    assert splice.start(GENERATION + 1)
    heads = [
        float(taken[0, 0])
        for _ in range(capacity)
        if (taken := splice.take()) is not None
    ]
    assert heads == [1.0] * capacity


def beat_draft(monkeypatch: pytest.MonkeyPatch, bend: Bend | None) -> None:
    cross = LABELS[300]
    beat = replace(volume(cross, 0.5, 0.25), beat=True)
    coming = unstretched(B, 50, 25, 0)
    draft = Draft(Handover(cross, 0, 0), *coming, 2400, 2400, beat, None, bend)

    def drafted(*_: object) -> Draft:
        return draft

    monkeypatch.setattr("ritmelli.audio.transition.planner.on_beat", drafted)


def unasked(*_: object) -> bool:
    raise AssertionError("the bend of a late plan reached the feeder")


@pytest.mark.parametrize(("clock", "bend"), [(90.0, refused), (LABELS[270], unasked)])
def test_a_bend_refused_or_late_for_its_bent_block_crosses_by_volume_on_a_as_it_was(
    monkeypatch: pytest.MonkeyPatch, clock: float, bend: Callable[..., bool]
) -> None:
    beat_draft(monkeypatch, BEND)
    planned = plan(HARD, 0.0, B, 0.0, Splice(25), GENERATION, lambda: clock, bend)
    assert planned == Planned(6975, 6945, 75, 0.75, 0.0, volume(99.75, 0.5, 0.25))


@pytest.mark.parametrize(
    ("clock", "at", "at_block", "latest"),
    [(-math.inf, LABELS[474], 6974, 6944), (99.8, LABELS[500] + 0.01, 7001, 7001)],
)
def test_a_beat_plan_with_no_bend_of_its_own_crosses_a_bent_a_by_volume_in_its_labels(
    monkeypatch: pytest.MonkeyPatch, clock: float, at: float, at_block: int, latest: int
) -> None:
    beat_draft(monkeypatch, None)
    out = HARD._replace(bent=(6500, LABELS))
    planned = plan(out, 0.0, B, 0.0, Splice(25), GENERATION, lambda: clock)
    assert planned == Planned(at_block, latest, 75, 0.75, 0.0, volume(at, 0.5, 0.25))
