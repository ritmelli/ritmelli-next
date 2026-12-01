from ritmelli.features.autoplay.autoplay import Autoplay
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import SaveSettings
from ritmelli.testing import run

MINE = Entry("q1", "mock:one", "One")
SIMILAR = Entry("q2", "mock:two", "Two", similar=True)
QUEUE = QueueState(items=(SIMILAR, MINE), built_order=("q1", "q2"))


def test_off_takes_the_similar_entries_out_and_saves_it_off() -> None:
    start = State().put(QUEUE).put(AutoplayState(refused=("mock:gone",)))
    assert run(start, Autoplay(on=False)) == Outcome(
        State()
        .put(QueueState(items=(MINE,), built_order=("q1",)))
        .put(AutoplayState(on=False, refused=("mock:gone",))),
        effects=(SaveSettings("autoplay.on", False),),
    )


def test_on_leaves_the_queue_as_it_is_and_saves_it_on() -> None:
    start = State().put(QUEUE).put(AutoplayState(on=False))
    assert run(start, Autoplay(on=True)) == Outcome(
        State().put(QUEUE).put(AutoplayState(on=True)),
        effects=(SaveSettings("autoplay.on", True),),
    )


def test_its_example_leaves_a_new_install_on_and_saves_it() -> None:
    on = (Autoplay.EXAMPLE or {}).get("on")
    assert isinstance(on, bool)
    assert run(State(), Autoplay(on)) == Outcome(
        State().put(AutoplayState()), effects=(SaveSettings("autoplay.on", True),)
    )
