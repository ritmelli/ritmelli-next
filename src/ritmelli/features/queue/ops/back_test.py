from ritmelli.features.playback.state import Track
from ritmelli.features.queue.ops.back import back
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State


def test_the_last_track_leaves_the_history_and_the_tracks_before_it_stay() -> None:
    zero, one = Track("mock:zero", "Zero"), Track("mock:one", "One")
    history = State().put(QueueState(history=(zero, one)))
    assert back(history) == (State().put(QueueState(history=(zero,))), one)


def test_an_empty_history_gives_nothing_back() -> None:
    assert back(State()) is None
