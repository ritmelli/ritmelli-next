from ritmelli.audio.effects import DeckFailed, LoadDeck
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.on_deck_failed import deck_failed
from ritmelli.kernel import Message, Outcome, Rejected, State


def test_an_entry_whose_deck_failed_stays_out_and_the_deck_says_why() -> None:
    deck = State().put(PlaybackState(Track("mock:broken", "Broken")))
    event = DeckFailed(
        LoadDeck("memory:mock:broken", 0.0, False, None), "mock stream broken"
    )
    why = {"title": "Broken", "detail": "mock stream broken"}
    text = 'Couldn\'t play "Broken" from the queue (mock stream broken).'
    assert deck_failed(deck, event) == Outcome(
        State().put(PlaybackState(error=Message("queue.play_failed", why, text))),
        rejected=Rejected("queue.play_failed", **why),
    )


def test_a_failure_that_finds_no_track_on_the_deck_drops() -> None:
    empty = State().put(PlaybackState())
    event = DeckFailed(
        LoadDeck("memory:mock:broken", 0.0, False, None), "mock stream broken"
    )
    assert deck_failed(empty, event) == Outcome(empty)
