from ritmelli.features.queue.ops.place import place
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State

Q1 = Entry("q1", "mock:one", "One")
Q2 = Entry("q2", "mock:two", "Two")
S3 = Entry("q3", "mock:three", "Three", similar=True)
NEW = Entry("q9", "mock:nine", "Nine")


def test_the_entry_goes_before_the_first_similar_entry_with_no_draw() -> None:
    start = State().put(QueueState(items=(Q1, S3, Q2), seed=3))
    assert place(start, NEW, False) == (
        State().put(QueueState(items=(Q1, NEW, S3, Q2), seed=3)),
        1,
    )


def test_next_puts_it_first_in_the_queue_and_in_the_built_order_with_no_draw() -> None:
    shuffled = QueueState(
        items=(Q2, Q1, S3), shuffle=True, built_order=("q1", "q2", "q3"), seed=3
    )
    assert place(State().put(shuffled), NEW, True) == (
        State().put(
            QueueState(
                items=(NEW, Q2, Q1, S3),
                shuffle=True,
                built_order=("q9", "q1", "q2", "q3"),
                seed=3,
            )
        ),
        0,
    )


def test_shuffle_draws_the_place_and_the_built_order_puts_it_before_similar() -> None:
    shuffled = QueueState(
        items=(Q2, Q1, S3), shuffle=True, built_order=("q1", "q2", "q3"), seed=3
    )
    assert place(State().put(shuffled), NEW, False) == (
        State().put(
            QueueState(
                items=(Q2, NEW, Q1, S3),
                shuffle=True,
                built_order=("q1", "q2", "q9", "q3"),
                seed=5622533601426856843,
            )
        ),
        1,
    )
