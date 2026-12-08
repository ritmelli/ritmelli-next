from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.queue.ops.went_back import WentBack, went_back
from ritmelli.features.queue.state import Entry, QueueState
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


def test_a_pasted_link_goes_back_to_the_queue_with_the_video_its_stream_gave() -> None:
    link = "youtube:https://www.youtube.com/live/abcdefghijk?si=deck"
    live = PlaybackState(Track(link, "Live", video="abcdefghijk"), "playing")
    start = State().put(QueueState(history=(ONE,))).put(live)
    back = Entry("q0", link, "Live", video="abcdefghijk")
    assert went_back(start, False).state[QueueState].items == (back,)


def test_a_similar_track_goes_back_to_the_queue_with_its_similar_mark() -> None:
    similar = PlaybackState(
        Track("mock:two", "Two", similar=True, seed_title="One"), "playing"
    )
    start = State().put(QueueState(history=(ONE,))).put(similar)
    back = Entry("q0", "mock:two", "Two", similar=True, seed_title="One")
    assert went_back(start, False).state[QueueState].items == (back,)
