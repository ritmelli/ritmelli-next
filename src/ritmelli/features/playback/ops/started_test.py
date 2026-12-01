from ritmelli.audio.effects import PauseDeck
from ritmelli.features.playback.ops.started import NowPlaying, started
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.kernel import State

ONE = Track("mock:one", "One")


def test_started_plays_the_deck_from_the_anchor_it_gives_and_names_the_track() -> None:
    loading = PlaybackState(ONE, "loading", anchor=Anchor(0, 30.0), starting=True)
    state, now, pause = started(State().put(loading), 7, 30.0)
    assert state[PlaybackState] == PlaybackState(ONE, "playing", anchor=Anchor(7, 30.0))
    assert (now, pause) == (NowPlaying("mock:one", "One"), ())


def test_a_deck_paused_while_it_loaded_stays_paused_and_pauses_the_sound() -> None:
    held = PlaybackState(ONE, "paused", anchor=Anchor(0, 42.0), starting=True)
    state, now, pause = started(State().put(held), 7, 42.0)
    assert state[PlaybackState] == PlaybackState(ONE, "paused", anchor=Anchor(7, 42.0))
    assert (now, pause) == (NowPlaying("mock:one", "One"), (PauseDeck(),))


def test_a_deck_with_no_track_stays_as_it_was_and_names_no_track() -> None:
    empty = State().put(PlaybackState())
    assert started(empty, 7, 30.0) == (empty, None, ())
