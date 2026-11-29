from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.ops.advance import advance
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State

ZERO = Track("mock:zero", "Zero")
Q1 = Entry("q1", "mock:one", "One")


def test_the_history_keeps_the_last_50_tracks() -> None:
    fifty = tuple(Track(f"mock:{n}", str(n)) for n in range(50))
    queue = QueueState(items=(Q1,), history=fifty)
    state = State().put(queue).put(PlaybackState(track=ZERO))
    assert advance(state) == (state.put(QueueState(history=(*fifty[1:], ZERO))), Q1)


def test_with_no_track_on_the_deck_the_history_stays() -> None:
    state = State().put(QueueState(items=(Q1,), history=(ZERO,)))
    assert advance(state) == (State().put(QueueState(history=(ZERO,))), Q1)
