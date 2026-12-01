from ritmelli.features.playback.ops.errored import errored
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Message, State


def test_errored_puts_the_error_on_the_deck_and_keeps_its_track() -> None:
    refused = Message("queue.play_failed", {"title": "Two"}, "Could not play Two.")
    one = Track("mock:one", "One")
    deck = PlaybackState(one, error=refused)
    assert errored(State().put(PlaybackState(one)), refused)[PlaybackState] == deck
