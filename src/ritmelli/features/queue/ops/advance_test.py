from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.ops.advance import advance
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import Resolve

ZERO = Track("mock:zero", "Zero")
Q1 = Entry("q1", "mock:one", "One")
LOADING = PlaybackState(track=Track("mock:one", "One"), status="loading")
RESOLVE = Resolve("mock:one", lane="deck.load")


def test_the_history_keeps_the_last_50_tracks() -> None:
    fifty = tuple(Track(f"mock:{n}", str(n)) for n in range(50))
    queue = QueueState(items=(Q1,), history=fifty)
    state = State().put(queue).put(PlaybackState(track=ZERO))
    left = QueueState(history=(*fifty[1:], ZERO))
    assert advance(state) == (State().put(left).put(LOADING), RESOLVE)


def test_with_no_track_on_the_deck_the_history_stays() -> None:
    state = State().put(QueueState(items=(Q1,), history=(ZERO,)))
    left = QueueState(history=(ZERO,))
    assert advance(state) == (State().put(left).put(LOADING), RESOLVE)


def test_a_named_entry_leaves_from_the_middle_of_the_queue() -> None:
    q0, q2 = Entry("q0", "mock:zero", "Zero"), Entry("q2", "mock:two", "Two")
    state = State().put(QueueState(items=(q0, Q1, q2)))
    left = QueueState(items=(q0, q2))
    assert advance(state, qid="q1") == (State().put(left).put(LOADING), RESOLVE)
