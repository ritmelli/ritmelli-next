from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.on_resolve_failed import resolve_failed
from ritmelli.kernel import Message, Outcome, Rejected, State
from ritmelli.sources.effects import Resolve, ResolveFailed


def test_an_entry_whose_stream_was_refused_stays_out_and_the_deck_says_why() -> None:
    loading = State().put(PlaybackState(Track("mock:refuse", "Refuse"), "loading"))
    event = ResolveFailed(Resolve("mock:refuse"), "mock refused")
    why = {"title": "Refuse", "reason": "mock refused"}
    text = 'Couldn\'t play "Refuse" from the queue (mock refused).'
    assert resolve_failed(loading, event) == Outcome(
        State().put(PlaybackState(error=Message("queue.play_failed", why, text))),
        rejected=Rejected("queue.play_failed", **why),
    )
