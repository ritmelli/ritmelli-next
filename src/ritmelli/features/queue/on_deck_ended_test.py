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
    start = State().put(queue).put(PlaybackState(ENDS, error=refused))
    one = Track("mock:one", "One")
    deck = PlaybackState(one, "loading", error=refused, anchor=Anchor(0, 0.0))
    after = State().put(QueueState(history=(ENDS,))).put(deck)
    assert deck_ended(start, DeckEnded(LOAD, 9, 180.0)) == Outcome(
        after, effects=(Resolve("mock:one", lane="deck.load"),)
    )


def test_with_no_queue_the_deck_ends_with_its_track_where_it_ended() -> None:
    start = State().put(PlaybackState(ENDS))
    deck = PlaybackState(ENDS, "ended", anchor=Anchor(9, 180.0))
    assert deck_ended(start, DeckEnded(LOAD, 9, 180.0)) == Outcome(State().put(deck))


def test_the_same_load_ends_twice_when_a_seek_plays_it_again() -> None:
    end, again = DeckEnded(LOAD, 9, 180.0), DeckEnded(LOAD, 15, 180.0)
    first = deck_ended(State().put(PlaybackState(ENDS)), end).state
    sought = first.put(replace(first[PlaybackState], status="playing"))
    deck = PlaybackState(ENDS, "ended", anchor=Anchor(15, 180.0))
    assert deck_ended(sought, again) == Outcome(State().put(deck))
