from ritmelli.audio.effects import ResumeDeck, SeekDeck
from ritmelli.features.playback.resume import Resume
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import DeckAsked, QueueState
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.testing import run

ONE = Track("mock:one", "One")


def test_the_example_with_nothing_played_refuses_and_changes_nothing() -> None:
    example = Resume(**(Resume.EXAMPLE or {}))
    assert run(State(), example) == Outcome(
        State(), rejected=Rejected("playback.nothing_to_resume")
    )


def test_an_idle_deck_plays_the_last_record_again_and_it_leaves_the_history() -> None:
    stopped = State().put(QueueState(history=(ONE,)))
    assert run(stopped, Resume()) == Outcome(
        State().put(QueueState()), events=(DeckAsked(ONE, 0.0, False),)
    )


def test_a_paused_deck_plays_on_and_an_ended_one_plays_again_from_0() -> None:
    playing = State().put(PlaybackState(ONE, "playing"))
    assert run(PlaybackState(ONE, "paused"), Resume()) == Outcome(
        playing, effects=(ResumeDeck(),)
    )
    assert run(PlaybackState(ONE, "ended"), Resume()) == Outcome(
        playing, effects=(SeekDeck(0.0),)
    )
