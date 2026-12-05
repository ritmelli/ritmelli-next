from dataclasses import replace

import pytest

from ritmelli.features.queue.shuffle import Shuffle
from ritmelli.features.queue.similar_order_test import (
    FAST,
    LATE,
    NEAR,
    SLOW,
    mine,
    order,
    queued,
)
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State
from ritmelli.testing import run

OFF = queued(mine("q3", LATE), mine("q4", SLOW), NEAR, FAST)
ON = queued(mine("q4", SLOW), mine("q3", LATE), FAST, NEAR)
SHUFFLED = replace(ON[QueueState], shuffle=True, built_order=("q3", "q4", "q2", "q1"))


@pytest.mark.parametrize(
    ("start", "on", "after"),
    [
        (OFF, True, ["q4", "q3", "q2", "q1"]),
        (ON.put(SHUFFLED), False, ["q3", "q4", "q1", "q2"]),
    ],
)
def test_shuffle_on_and_off_order_the_similar_entries_from_the_new_last_one(
    start: State, on: bool, after: list[str]
) -> None:
    assert order(run(start, Shuffle(on=on)).state) == after
