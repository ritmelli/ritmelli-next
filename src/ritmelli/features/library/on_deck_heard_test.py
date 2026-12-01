from dataclasses import replace

import pytest

from ritmelli.features.library.on_deck_heard import deck_heard
from ritmelli.features.library.state import DeckHeard, LibraryState, Record
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait

LONG = Record("r1", "Long", 200.0, None, None, None, "2000-01-01T00:00:00")
SHORT = Record("r2", "Short", 20.0, "bbbbbbbbbbb", None, None, "2000-01-01T00:00:00")
SHELF = LibraryState(shelf=(LONG, SHORT))
COUNTING = replace(SHELF, listen_ref="shelf:r1", listen_from=10.0, listen_left=30.0)
PAUSED = replace(COUNTING, listen_from=39.5, listen_left=0.5)
COUNTED = replace(COUNTING, listen_from=40.0, listen_left=0.0)


def _waits(seconds: float) -> tuple[Wait, ...]:
    return (Wait(seconds, lane="library.listen"),)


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
    paused = deck_heard(State().put(COUNTING), DeckHeard("shelf:r1", 39.5, False))
    assert paused == Outcome(State().put(PAUSED))
    resumed = deck_heard(paused.state, DeckHeard("shelf:r1", 39.5, True))
    assert resumed == Outcome(State().put(PAUSED), effects=_waits(0.5))


def test_a_move_forward_waits_for_what_was_left_and_not_for_what_it_skipped() -> None:
    moved = replace(PAUSED, listen_from=100.0)
    assert deck_heard(State().put(PAUSED), DeckHeard("shelf:r1", 100.0, True)) == (
        Outcome(State().put(moved), effects=_waits(0.5))
    )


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
