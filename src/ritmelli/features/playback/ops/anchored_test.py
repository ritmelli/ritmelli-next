from ritmelli.features.playback.ops.anchored import anchored
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.kernel import State


def test_anchored_moves_only_the_anchor_of_the_deck() -> None:
    one = Track("shelf:r1", "One")
    paused = State().put(PlaybackState(one, "paused", anchor=Anchor(0, 0.0)))
    moved = PlaybackState(one, "paused", anchor=Anchor(7, 30.0))
    assert anchored(paused, 7, 30.0)[PlaybackState] == moved
