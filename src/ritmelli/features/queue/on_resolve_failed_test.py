from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.on_resolve_failed import resolve_failed
from ritmelli.features.queue.skip import Skip
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Message, Outcome, Rejected, State
from ritmelli.sources.effects import Resolve, ResolveFailed
from ritmelli.testing import run


def test_an_entry_whose_stream_was_refused_stays_out_and_the_deck_says_why() -> None:
    refuse, two = Entry("q1", "mock:refuse", "Refuse"), Entry("q2", "mock:two", "Two")
    skipped = run(QueueState(items=(refuse, two)), Skip())
    event = ResolveFailed(Resolve("mock:refuse", lane="deck.load"), "mock refused")
    why = {"title": "Refuse", "reason": "mock refused"}
    text = 'Couldn\'t play "Refuse" from the queue (mock refused).'
    assert resolve_failed(skipped.state, event) == Outcome(
        State()
        .put(QueueState(items=(two,)))
        .put(PlaybackState(error=Message("queue.play_failed", why, text))),
        rejected=Rejected("queue.play_failed", **why),
    )
