from ritmelli.features.playback.ops.ended import ended
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.kernel import State


def test_ended_keeps_the_track_on_the_deck_anchored_where_it_ended() -> None:
    one = Track("mock:one", "One")
    deck = PlaybackState(one, "ended", anchor=Anchor(9, 180.0))
    assert ended(State().put(PlaybackState(one)), 9, 180.0)[PlaybackState] == deck
