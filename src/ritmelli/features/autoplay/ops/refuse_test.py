from ritmelli.features.autoplay.ops.refuse import refuse
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.queue.state import Entry
from ritmelli.kernel import State

COMMON = Entry("q1", "mock:one", "One")
SIMILAR = Entry("q2", "mock:two", "Two", similar=True)
REFUSED = Entry("q3", "mock:three", "Three", similar=True)


def test_only_the_similar_entries_are_refused() -> None:
    refused = AutoplayState(refused=("mock:two",))
    assert refuse(State(), (COMMON, SIMILAR)) == State().put(refused)


def test_a_ref_already_refused_stays_once_and_a_new_one_goes_after_it() -> None:
    start = State().put(AutoplayState(refused=("mock:three",)))
    refused = AutoplayState(refused=("mock:three", "mock:two"))
    assert refuse(start, (SIMILAR, REFUSED)) == State().put(refused)
