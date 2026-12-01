from ritmelli.audio.effects import LoadDeck
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.queue.on_deck_asked import deck_asked
from ritmelli.features.queue.on_resolved import resolved
from ritmelli.features.queue.state import DeckAsked, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolve, Resolved

RESOLVE = Resolve("shelf:r1", lane="deck.load")


def test_the_asked_second_and_repeat_go_on_to_the_load_of_the_deck() -> None:
    one = Track("shelf:r1", "One")
    asked = deck_asked(State(), DeckAsked(one, 30.0, True))
    loading = PlaybackState(one, "loading", repeat=True, anchor=Anchor(0, 30.0))
    assert asked == Outcome(State().put(loading), effects=(RESOLVE,))
    load_deck = LoadDeck("memory:shelf:r1", 30.0, True, None, lane="deck.load")
    stream = Resolved(RESOLVE, "memory:shelf:r1")
    assert resolved(asked.state, stream) == Outcome(asked.state, reply_on=load_deck)


def test_the_track_on_the_deck_goes_to_the_history_and_the_start_is_cut() -> None:
    zero, one = Track("mock:zero", "Zero"), Track("shelf:r1", "One", 200.0)
    playing = State().put(PlaybackState(zero, "playing", anchor=Anchor(9, 12.0)))
    deck = PlaybackState(one, "loading", anchor=Anchor(0, 199.95))
    after = State().put(QueueState(history=(zero,))).put(deck)
    asked = DeckAsked(one, 500.0, False)
    assert deck_asked(playing, asked) == Outcome(after, effects=(RESOLVE,))
