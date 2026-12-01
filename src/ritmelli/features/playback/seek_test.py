import json

from ritmelli.audio.effects import SeekDeck
from ritmelli.features.playback.seek import Seek
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.testing import run

ONE = Track("mock:one", "One", 100.0)


def test_the_example_seeks_the_playing_deck_and_its_anchor_waits_for_the_deck() -> None:
    playing = State().put(PlaybackState(ONE, "playing", anchor=Anchor(9, 12.0)))
    example = Seek(**json.loads(json.dumps(Seek.EXAMPLE)))
    assert run(playing, example) == Outcome(playing, effects=(SeekDeck(30.0),))


def test_a_paused_deck_stays_paused_cut_at_its_end_and_an_ended_one_plays() -> None:
    paused = State().put(PlaybackState(ONE, "paused"))
    assert run(paused, Seek(150.0)) == Outcome(paused, effects=(SeekDeck(99.95),))
    assert run(PlaybackState(ONE, "ended"), Seek(20.0)) == Outcome(
        State().put(PlaybackState(ONE, "playing")), effects=(SeekDeck(20.0),)
    )


def test_an_empty_deck_or_one_that_still_loads_refuses_and_changes_nothing() -> None:
    loading = State().put(PlaybackState(ONE, "loading", starting=True))
    assert run(State(), Seek(30.0)) == Outcome(
        State(), rejected=Rejected("playback.nothing_on_deck")
    )
    assert run(loading, Seek(30.0)) == Outcome(
        loading, rejected=Rejected("playback.loading")
    )
