from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked, TempoAsked
from ritmelli.features.queue.remove import Remove
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import NextChanged
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.testing import run

ONE = Entry("q1", "mock:one", "One")
TWO = Entry("q2", "mock:two", "Aa - Bb", similar=True)
QUEUE = QueueState(items=(ONE, TWO), shuffle=True, built_order=("q1", "q2"))
START = State().put(QUEUE).put(AutoplayState())


def test_a_similar_entry_leaves_the_queue_and_the_built_order_and_stays_out() -> None:
    left = QueueState(items=(ONE,), shuffle=True, built_order=("q1",))
    refused = AutoplayState(refused=("mock:two",), left_out_songs=("aa bb",))
    assert run(START, Remove("q2")) == Outcome(
        START.put(left).put(refused), events=(SimilarAsked(),)
    )


def test_a_common_entry_leaves_and_is_not_refused() -> None:
    left = QueueState(items=(TWO,), shuffle=True, built_order=("q2",))
    events = (TempoAsked(), NextChanged())
    assert run(START, Remove("q1")) == Outcome(START.put(left), events=events)


def test_an_entry_that_already_left_refuses_and_changes_nothing() -> None:
    assert run(START, Remove("q3")) == Outcome(START, rejected=Rejected("queue.gone"))
