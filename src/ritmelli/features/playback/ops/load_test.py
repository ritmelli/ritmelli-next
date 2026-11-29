from ritmelli.features.playback.ops.load import load
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Message, State
from ritmelli.sources.effects import Resolve


def test_load_puts_the_track_on_the_deck_clears_the_error_and_resolves_it() -> None:
    refused = Message("queue.play_failed", {}, "Could not play Two.")
    one = Track("mock:one", "One")
    state, effect = load(State().put(PlaybackState(error=refused)), one)
    assert state[PlaybackState] == PlaybackState(track=one, status="loading")
    assert effect == Resolve("mock:one", lane="deck.load")
