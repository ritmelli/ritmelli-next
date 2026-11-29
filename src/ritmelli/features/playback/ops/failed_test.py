from ritmelli.features.playback.ops.failed import failed
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Message, State


def test_failed_takes_the_track_off_the_deck_and_keeps_the_error() -> None:
    refused = Message("queue.play_failed", {"title": "One"}, "Could not play One.")
    loading = State().put(PlaybackState(Track("mock:one", "One"), "loading"))
    assert failed(loading, refused)[PlaybackState] == PlaybackState(error=refused)
