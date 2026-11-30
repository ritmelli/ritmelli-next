from ritmelli.features.playback.ops.stopped import stopped
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.kernel import State


def test_stopped_takes_the_track_and_its_anchor_off_the_deck() -> None:
    one = Track("mock:one", "One")
    playing = State().put(PlaybackState(one, "playing", anchor=Anchor(0, 12.0)))
    assert stopped(playing)[PlaybackState] == PlaybackState()
