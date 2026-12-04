from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked
from ritmelli.features.queue.clear import Clear
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import NextChanged
from ritmelli.kernel import Outcome, State
from ritmelli.testing import run


def test_the_queue_and_the_built_order_empty_and_a_similar_entry_stays_out() -> None:
    items = (Entry("q2", "mock:two", "Two", similar=True),)
    queue = QueueState(items=items, built_order=("q2",))
    refused = AutoplayState(refused=("mock:two",))
    assert run(queue, Clear()) == Outcome(
        State().put(QueueState()).put(refused), events=(SimilarAsked(), NextChanged())
    )
