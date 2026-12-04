from dataclasses import replace

import pytest

from ritmelli.audio.effects import DeckPaused, DeckResumed, PauseDeck, ResumeDeck
from ritmelli.features.library.on_deck_heard import deck_heard
from ritmelli.features.library.state import DeckHeard, LibraryState, Record
from ritmelli.features.playback.ops.held import held
from ritmelli.features.playback.ops.load import load
from ritmelli.features.playback.ops.paused import paused
from ritmelli.features.playback.ops.resumed import resumed
from ritmelli.features.playback.ops.spun import spun
from ritmelli.features.playback.ops.started import started
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, Result, State
from ritmelli.ports.clock.effects import Wait

UNTIMED = Record("r1", "Untimed", None, None, None, None, "2000-01-01T00:00:00")
SHORT = Record("r2", "Short", 20.0, "bbbbbbbbbbb", None, None, "2000-01-01T00:00:00")
LONG = Record("r3", "Long", 200.0, None, None, None, "2000-01-01T00:00:00")
SHELF = LibraryState(shelf=(UNTIMED, SHORT))
COUNTING = replace(SHELF, listen_ref="shelf:r1", listen_from=10.0, listen_left=30.0)
PAUSED = replace(COUNTING, listen_from=39.5, listen_left=0.5)
COUNTED = replace(COUNTING, listen_from=40.0, listen_left=0.0)


def _waits(seconds: float) -> tuple[Wait, ...]:
    return (Wait(seconds, lane="library.listen"),)


def _heard(outcome: Outcome[Result]) -> Outcome[Result]:
    heard: Outcome[Result] = Outcome(outcome.state)
    for event in outcome.events:
        if isinstance(event, DeckHeard):
            heard = deck_heard(heard.state, event)
    return heard


@pytest.mark.parametrize(
    ("ref", "left"), [("youtube:bbbbbbbbbbb", 16.0), ("youtube:ccccccccccc", 30.0)]
)
def test_another_record_waits_30_s_or_80_percent_of_a_shorter_one(
    ref: str, left: float
) -> None:
    heard = replace(COUNTING, listen_ref=ref, listen_from=50.0, listen_left=left)
    assert deck_heard(State().put(COUNTING), DeckHeard(ref, 50.0, True)) == Outcome(
        State().put(heard), effects=_waits(left)
    )


def test_a_pause_takes_off_what_played_and_the_resume_waits_for_the_rest() -> None:
    pause = deck_heard(State().put(COUNTING), DeckHeard("shelf:r1", 39.5, False))
    assert pause == Outcome(State().put(PAUSED))
    resume = deck_heard(pause.state, DeckHeard("shelf:r1", 39.5, True))
    assert resume == Outcome(State().put(PAUSED), effects=_waits(0.5))


def test_a_move_back_before_the_stretch_counts_the_record_again() -> None:
    again = replace(COUNTED, listen_from=0.0, listen_left=30.0)
    assert deck_heard(State().put(COUNTED), DeckHeard("shelf:r1", 0.0, True)) == (
        Outcome(State().put(again), effects=_waits(30.0))
    )


def test_a_move_forward_after_the_listen_counted_waits_for_nothing() -> None:
    moved = replace(COUNTED, listen_from=90.0)
    assert deck_heard(State().put(COUNTED), DeckHeard("shelf:r1", 90.0, True)) == (
        Outcome(State().put(moved))
    )


def test_a_record_paused_as_it_started_waits_at_the_resume_for_what_it_lacked() -> None:
    track = Track("shelf:r3", "Long", 200.0)
    state = State().put(LibraryState(shelf=(LONG,))).put(PlaybackState())
    state, _ = load(state, track, 0.0, False)
    state = _heard(started(state, 1, 0.0)).state
    state, _ = load(state, track, 100.0, False)
    state, _ = paused(state)
    state = _heard(started(state, 5, 100.0)).state
    state = _heard(held(state, DeckPaused(PauseDeck(), 6, 100.0))).state
    resume = resumed(state)
    going = _heard(spun(resume.state, DeckResumed(ResumeDeck(), 7, 100.0)))
    assert going.effects == _waits(30.0)
