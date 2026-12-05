import pytest

from ritmelli.audio.core.deck_test import block
from ritmelli.audio.core.splice import Splice
from ritmelli.audio.transition.planner import Planned, plan
from ritmelli.audio.transition.planner_test import GENERATION, HARD, B, kept


@pytest.mark.parametrize(("capacity", "length"), [(24, 76), (25, 75)])
def test_a_splice_past_its_capacity_or_past_the_kept_b_is_refused_unwritten(
    capacity: int, length: int
) -> None:
    splice = Splice(capacity)
    for index in range(capacity):
        splice.write(index, block(1.0), 0.0)
    result = plan(
        HARD, 0.0, kept(0.0, 0, B.blocks[:length]), 0.0, splice, GENERATION, None
    )
    assert (None if isinstance(result, Planned) else result.reason) == "short_start"
    splice.seal(GENERATION + 1, capacity)
    assert splice.start(GENERATION + 1)
    heads = [
        float(taken[0, 0])
        for _ in range(capacity)
        if (taken := splice.take()) is not None
    ]
    assert heads == [1.0] * capacity
