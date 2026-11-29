from ritmelli.features.playback.ops.started import NowPlaying, started
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import State


def test_started_plays_the_deck_and_says_which_track_plays() -> None:
    one = Track("mock:one", "One")
    state, now = started(State().put(PlaybackState(track=one, status="loading")))
    assert state[PlaybackState] == PlaybackState(track=one, status="playing")
    assert now == NowPlaying("mock:one", "One")


def test_a_deck_with_no_track_stays_as_it_was_and_names_no_track() -> None:
    empty = State().put(PlaybackState())
    assert started(empty) == (empty, None)
