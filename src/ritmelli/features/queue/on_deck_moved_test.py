from ritmelli.audio.effects import DeckMoved, SeekDeck
from ritmelli.features.library.state import DeckHeard
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.queue.on_deck_moved import deck_moved
from ritmelli.features.transition.state import DeckChanged
from ritmelli.kernel import Outcome, State

TWO = Track("mock:two", "Two")
MOVED = DeckMoved(SeekDeck(0.0), 7, 0.0)


def test_the_seek_of_the_queue_moves_the_anchor_of_the_playing_deck() -> None:
    playing = State().put(PlaybackState(TWO, "playing", anchor=Anchor(4, 50.0)))
    moved = State().put(PlaybackState(TWO, "playing", anchor=Anchor(7, 0.0)))
    heard = DeckHeard("mock:two", 0.0, True)
    changed = DeckChanged(moved=True)
    assert deck_moved(playing, MOVED) == Outcome(moved, events=(heard, changed))
