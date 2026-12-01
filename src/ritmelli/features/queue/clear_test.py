from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.queue.clear import Clear
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.testing import run


def test_the_queue_and_the_built_order_empty_and_only_similar_ones_stay_out() -> None:
    items = (
        Entry("q1", "mock:one", "One"),
        Entry("q2", "mock:two", "Two", similar=True),
    )
    queue = QueueState(items=items, built_order=("q1", "q2"))
    refused = AutoplayState(refused=("mock:two",))
    assert run(queue, Clear()) == Outcome(State().put(QueueState()).put(refused))
