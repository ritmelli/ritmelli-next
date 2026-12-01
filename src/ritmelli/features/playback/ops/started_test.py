from ritmelli.features.playback.ops.started import NowPlaying, started
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.kernel import State


def test_started_plays_the_deck_from_the_anchor_it_gives_and_names_the_track() -> None:
    one = Track("mock:one", "One")
    loading = State().put(PlaybackState(one, "loading", anchor=Anchor(0, 30.0)))
    state, now = started(loading, 7, 30.0)
    assert state[PlaybackState] == PlaybackState(one, "playing", anchor=Anchor(7, 30.0))
    assert now == NowPlaying("mock:one", "One")


def test_a_deck_with_no_track_stays_as_it_was_and_names_no_track() -> None:
    empty = State().put(PlaybackState())
    assert started(empty, 7, 30.0) == (empty, None)
