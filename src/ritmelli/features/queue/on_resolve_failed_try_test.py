from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.on_resolve_failed import resolve_failed
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolve, ResolveFailed


def test_a_failed_try_with_another_left_asks_it_on_the_lane_and_keeps_the_reply() -> (
    None
):
    start = State().put(PlaybackState(Track("youtube:aaaaaaaaaaa", "One"), "loading"))
    first = Resolve("youtube:aaaaaaaaaaa", lane="deck.load")
    again = Resolve(first.ref, 2, 15.0, lane=first.lane)
    tried = ResolveFailed(first, "the youtube source quit without an answer", again)
    assert resolve_failed(start, tried) == Outcome(start, reply_on=again)
