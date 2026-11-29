from ritmelli.audio.effects import DeckFailed, LoadDeck
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.on_deck_failed import deck_failed
from ritmelli.features.queue.skip import Skip
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Message, Outcome, Rejected, State
from ritmelli.testing import run


def test_an_entry_whose_deck_failed_stays_out_and_the_deck_says_why() -> None:
    broken, two = Entry("q1", "mock:broken", "Broken"), Entry("q2", "mock:two", "Two")
    skipped = run(QueueState(items=(broken, two)), Skip())
    stream = LoadDeck("memory:mock:broken", lane="deck.load")
    event = DeckFailed(stream, "mock stream broken")
    why = {"title": "Broken", "reason": "mock stream broken"}
    text = 'Couldn\'t play "Broken" from the queue (mock stream broken).'
    assert deck_failed(skipped.state, event) == Outcome(
        State()
        .put(QueueState(items=(two,)))
        .put(PlaybackState(error=Message("queue.play_failed", why, text))),
        rejected=Rejected("queue.play_failed", **why),
    )
