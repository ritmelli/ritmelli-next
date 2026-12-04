from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.queue.ops.went_back import WentBack, went_back
from ritmelli.features.queue.state import QueueState
from ritmelli.features.transition.state import DeckChanged
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolve

ONE = Track("mock:one", "One")


def test_a_record_deleted_on_the_deck_does_not_go_back_to_the_queue() -> None:
    gone = PlaybackState(Track("shelf:r2", "Two"), "playing")
    start = State().put(QueueState(history=(ONE,))).put(gone)
    deck = PlaybackState(ONE, "loading", anchor=Anchor(0, 0.0), starting=True)
    assert went_back(start, False) == Outcome(
        State().put(QueueState()).put(deck),
        effects=(Resolve("mock:one", lane="deck.load"),),
        events=(DeckChanged(moved=True),),
        result=WentBack("previous"),
    )
