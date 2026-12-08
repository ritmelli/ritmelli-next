from ritmelli.audio.effects import PauseDeck
from ritmelli.features.library.state import DeckHeard
from ritmelli.features.playback.ops.started import NowPlaying, started
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.transition.state import DeckChanged
from ritmelli.kernel import Outcome, State

ONE = Track("mock:one", "One")
NOW = NowPlaying("mock:one", "One")
CHANGED = DeckChanged(moved=True)


def test_started_plays_the_deck_from_the_anchor_it_gives_and_names_the_track() -> None:
    loading = PlaybackState(
        ONE, "loading", anchor=Anchor(0, 30.0), starting=True, load_sent=True
    )
    playing = PlaybackState(ONE, "playing", anchor=Anchor(7, 30.0))
    assert started(State().put(loading), 7, 30.0) == Outcome(
        State().put(playing),
        events=(DeckHeard("mock:one", 30.0, True), CHANGED),
        result=NOW,
    )


def test_a_deck_paused_while_it_loaded_stays_paused_and_pauses_the_sound() -> None:
    held = PlaybackState(
        ONE, "paused", anchor=Anchor(0, 42.0), starting=True, load_sent=True
    )
    paused = PlaybackState(ONE, "paused", anchor=Anchor(7, 42.0))
    assert started(State().put(held), 7, 42.0) == Outcome(
        State().put(paused), effects=(PauseDeck(),), events=(CHANGED,), result=NOW
    )


def test_a_seek_after_the_load_left_does_not_seek_again_when_the_deck_starts() -> None:
    loading = PlaybackState(
        ONE, "loading", anchor=Anchor(0, 30.0), starting=True, load_sent=True
    )
    playing = PlaybackState(ONE, "playing", anchor=Anchor(7, 0.0))
    assert started(State().put(loading), 7, 0.0) == Outcome(
        State().put(playing),
        events=(DeckHeard("mock:one", 0.0, True), CHANGED),
        result=NOW,
    )


def test_a_deck_with_no_track_stays_as_it_was_and_names_no_track() -> None:
    empty = State().put(PlaybackState())
    assert started(empty, 7, 30.0) == Outcome(empty)
