from dataclasses import replace

import pytest

from ritmelli.audio.effects import DeckPaused, PauseDeck
from ritmelli.features.library.state import DeckHeard, LibraryState, Record
from ritmelli.features.playback.on_deck_paused import deck_paused
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import SaveShelf

ONE = Track("mock:one", "One")
PAUSED = DeckPaused(PauseDeck(), 9, 12.5)


def test_the_paused_deck_takes_the_anchor_and_its_record_keeps_the_second() -> None:
    record = Record("r1", "One", 200.0, None, None, None, "2000-01-01T00:00:00")
    deck = PlaybackState(Track("shelf:r1", "One"), "paused", anchor=Anchor(0, 3.0))
    held = State().put(LibraryState(shelf=(record,))).put(deck)
    shelf = (replace(record, last_position=12.5),)
    paused = replace(deck, anchor=Anchor(9, 12.5))
    after = held.put(LibraryState(shelf=shelf)).put(paused)
    heard, save = DeckHeard("shelf:r1", 12.5, False), SaveShelf(shelf)
    assert deck_paused(held, PAUSED) == Outcome(after, effects=(save,), events=(heard,))


@pytest.mark.parametrize(
    "deck",
    [
        PlaybackState(ONE, "paused", anchor=Anchor(0, 42.0), starting=True),
        PlaybackState(ONE, "playing", anchor=Anchor(0, 3.0)),
    ],
)
def test_a_late_pause_of_a_record_that_left_keeps_the_anchor(
    deck: PlaybackState,
) -> None:
    state = State().put(deck)
    assert deck_paused(state, PAUSED) == Outcome(state)
