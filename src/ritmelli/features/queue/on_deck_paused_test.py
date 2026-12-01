import pytest

from ritmelli.audio.effects import DeckPaused, PauseDeck
from ritmelli.features.library.state import DeckHeard
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.queue.on_deck_paused import deck_paused
from ritmelli.kernel import Outcome, State

ONE = Track("mock:one", "One")
PAUSED = DeckPaused(PauseDeck(), 9, 12.5)


def test_the_record_paused_as_it_started_takes_the_anchor_of_the_event() -> None:
    held = State().put(PlaybackState(ONE, "paused", anchor=Anchor(7, 42.0)))
    after = State().put(PlaybackState(ONE, "paused", anchor=Anchor(9, 12.5)))
    heard = DeckHeard("mock:one", 12.5, False)
    assert deck_paused(held, PAUSED) == Outcome(after, events=(heard,))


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
