import json

from ritmelli.features.queue.shuffle import Shuffle
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.testing import run

Q1 = Entry("q1", "mock:one", "One")
Q2 = Entry("q2", "mock:two", "Two")
Q3 = Entry("q3", "mock:three", "Three")
Q4 = Entry("q4", "mock:four", "Four")
S5 = Entry("q5", "mock:five", "Five", similar=True)
S6 = Entry("q6", "mock:six", "Six", similar=True)


def test_the_example_shuffles_the_entries_of_a_person_and_the_seed_moves() -> None:
    example = Shuffle(**json.loads(json.dumps(Shuffle.EXAMPLE)))
    start = QueueState(items=(Q1, S5, Q2, Q3, S6))
    assert run(start, example) == Outcome(
        State().put(
            QueueState(
                items=(Q2, Q3, Q1, S5, S6),
                shuffle=True,
                built_order=("q1", "q5", "q2", "q3", "q6"),
                seed=6083784362008662038,
            )
        )
    )


def test_off_puts_the_built_order_back_without_the_gone_and_then_the_rest() -> None:
    start = QueueState(
        items=(Q4, Q3, Q1, S5), shuffle=True, built_order=("q1", "q2", "q3"), seed=7
    )
    assert run(start, Shuffle(on=False)) == Outcome(
        State().put(QueueState(items=(Q1, Q3, Q4, S5), seed=7))
    )


def test_the_same_value_as_before_changes_nothing() -> None:
    on = QueueState(items=(Q2, Q1), shuffle=True, built_order=("q1", "q2"))
    off = QueueState(items=(Q2, Q1))
    assert [run(on, Shuffle(on=True)), run(off, Shuffle(on=False))] == [
        Outcome(State().put(on)),
        Outcome(State().put(off)),
    ]
