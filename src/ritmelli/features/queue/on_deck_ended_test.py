from dataclasses import replace

from ritmelli.audio.effects import DeckEnded, LoadDeck
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.queue.on_deck_ended import deck_ended
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Message, Outcome, State
from ritmelli.sources.effects import Resolve

ENDS = Track("mock:ends", "Ends")
LOAD = LoadDeck("memory:mock:ends", 0.0, False, None, lane="deck.load")


def test_the_first_entry_loads_the_track_goes_to_history_and_the_error_stays() -> None:
    refused = Message("queue.play_failed", {"title": "Two"}, "Could not play Two.")
    queue = QueueState(items=(Entry("q1", "mock:one", "One"),))
    start = State().put(queue).put(PlaybackState(ENDS, "playing", error=refused))
    one = Track("mock:one", "One")
    deck = PlaybackState(
        one, "loading", error=refused, anchor=Anchor(0, 0.0), starting=True
    )
    after = State().put(QueueState(history=(ENDS,))).put(deck)
    assert deck_ended(start, DeckEnded(LOAD, 9, 180.0)) == Outcome(
        after, effects=(Resolve("mock:one", lane="deck.load"),)
    )


def test_the_same_load_ends_twice_when_a_seek_plays_it_again() -> None:
    end, again = DeckEnded(LOAD, 9, 180.0), DeckEnded(LOAD, 15, 180.0)
    start = State().put(PlaybackState(ENDS))
    first = PlaybackState(ENDS, "ended", anchor=Anchor(9, 180.0))
    assert deck_ended(start, end) == Outcome(State().put(first))
    sought = State().put(replace(first, status="playing"))
    deck = PlaybackState(ENDS, "ended", anchor=Anchor(15, 180.0))
    assert deck_ended(sought, again) == Outcome(State().put(deck))
