from ritmelli.features.queue.ops.numbered import numbered
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State


def test_the_entry_takes_the_next_qid_and_the_count_moves_on() -> None:
    start = State().put(QueueState(next_qid=7))
    assert numbered(start, Entry("", "mock:one", "One")) == (
        State().put(QueueState(next_qid=8)),
        Entry("q7", "mock:one", "One"),
    )
