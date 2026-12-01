from ritmelli.features.playback.ops.load import load
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.kernel import Message, State
from ritmelli.sources.effects import Resolve


def test_load_cuts_the_start_keeps_repeat_clears_the_error_and_resolves() -> None:
    refused = Message("queue.play_failed", {}, "Could not play Two.")
    one = Track("mock:one", "One", 200.0)
    state, effect = load(State().put(PlaybackState(error=refused)), one, 500.0, True)
    cut = Anchor(0, 199.95)
    assert state[PlaybackState] == PlaybackState(
        one, "loading", repeat=True, anchor=cut, starting=True
    )
    assert effect == Resolve("mock:one", lane="deck.load")
