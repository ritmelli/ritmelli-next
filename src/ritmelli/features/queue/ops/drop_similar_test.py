from ritmelli.features.queue.ops.drop_similar import drop_similar
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State

MINE = Entry("q1", "mock:one", "One")
LATER = Entry("q2", "mock:two", "Two")
SIMILAR = Entry("q3", "mock:three", "Three", similar=True)
PINNED = Entry("q4", "mock:four", "Four", similar=True, pinned=True)


def test_every_similar_entry_leaves_the_queue_and_the_built_order() -> None:
    queue = QueueState(
        items=(LATER, SIMILAR, MINE, PINNED),
        shuffle=True,
        built_order=("q3", "q1", "q4", "q2"),
    )
    left = QueueState(items=(LATER, MINE), shuffle=True, built_order=("q1", "q2"))
    assert drop_similar(State().put(queue)) == State().put(left)
