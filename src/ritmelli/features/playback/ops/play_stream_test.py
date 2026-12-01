from ritmelli.audio.effects import LoadDeck
from ritmelli.features.playback.ops.play_stream import play_stream
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import State
from ritmelli.sources.effects import Resolve, Resolved


def test_play_stream_loads_the_resolved_stream_in_the_lane_of_the_deck() -> None:
    state = State().put(PlaybackState(Track("mock:one", "One"), "loading"))
    resolved = Resolved(Resolve("mock:one", lane="deck.load"), "memory:mock:one")
    deck = LoadDeck("memory:mock:one", 0.0, False, None, lane="deck.load")
    assert play_stream(state, resolved) == (state, deck)
