from dataclasses import replace
from typing import Literal

import pytest

from ritmelli.audio.effects import DeckMoved, SeekDeck
from ritmelli.features.playback.on_deck_moved import deck_moved
from ritmelli.features.playback.ops.ended import ended
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.kernel import Outcome, State

ONE = Track("mock:one", "One", 100.0)
MOVED = DeckMoved(SeekDeck(30.0), 9, 30.0)


@pytest.mark.parametrize("status", ["playing", "paused"])
def test_a_deck_that_plays_or_is_paused_takes_the_anchor_of_the_move(
    status: Literal["playing", "paused"],
) -> None:
    deck = PlaybackState(ONE, status, anchor=Anchor(0, 12.0))
    moved = replace(deck, anchor=Anchor(9, 30.0))
    assert deck_moved(State().put(deck), MOVED) == Outcome(State().put(moved))


def test_a_record_that_ends_between_the_seek_and_its_move_plays_again() -> None:
    over = ended(State().put(PlaybackState(ONE, "playing")), 4800, 100.0)
    again = PlaybackState(ONE, "playing", anchor=Anchor(9, 30.0))
    assert deck_moved(over, MOVED) == Outcome(State().put(again))


@pytest.mark.parametrize(
    "deck",
    [
        PlaybackState(),
        PlaybackState(ONE, "paused", anchor=Anchor(0, 42.0), starting=True),
    ],
)
def test_a_move_that_comes_after_its_record_left_changes_nothing(
    deck: PlaybackState,
) -> None:
    start = State().put(deck)
    assert deck_moved(start, MOVED) == Outcome(start)
