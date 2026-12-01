import pytest

from ritmelli.audio.effects import DeckMoved, SeekDeck
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.queue.on_deck_moved import deck_moved
from ritmelli.kernel import Outcome, State

TWO = Track("mock:two", "Two")
MOVED = DeckMoved(SeekDeck(0.0), 7, 0.0)


def test_the_seek_of_the_queue_moves_the_anchor_of_the_playing_deck() -> None:
    playing = State().put(PlaybackState(TWO, "playing", anchor=Anchor(4, 50.0)))
    moved = State().put(PlaybackState(TWO, "playing", anchor=Anchor(7, 0.0)))
    assert deck_moved(playing, MOVED) == Outcome(moved)


@pytest.mark.parametrize(
    "deck",
    [
        PlaybackState(TWO, "ended", anchor=Anchor(4, 200.0)),
        PlaybackState(TWO, "paused", anchor=Anchor(0, 30.0), starting=True),
    ],
)
def test_a_late_move_on_an_ended_or_loading_deck_changes_nothing(
    deck: PlaybackState,
) -> None:
    start = State().put(deck)
    assert deck_moved(start, MOVED) == Outcome(start)
