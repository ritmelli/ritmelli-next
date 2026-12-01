from ritmelli.audio.effects import LoadDeck
from ritmelli.features.playback.ops.play_stream import play_stream
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolve, Resolved

RESOLVED = Resolved(Resolve("mock:one", lane="deck.load"), "memory:mock:one")


def test_play_stream_loads_from_the_anchor_with_repeat_in_the_deck_lane() -> None:
    one = Track("mock:one", "One")
    state = State().put(
        PlaybackState(one, "loading", repeat=True, anchor=Anchor(0, 30.0))
    )
    load_deck = LoadDeck("memory:mock:one", 30.0, True, None, lane="deck.load")
    assert play_stream(state, RESOLVED) == Outcome(state, reply_on=load_deck)


def test_a_deck_with_no_anchor_loads_the_stream_from_second_0() -> None:
    state = State().put(PlaybackState(Track("mock:one", "One"), "loading"))
    deck = LoadDeck("memory:mock:one", 0.0, False, None, lane="deck.load")
    assert play_stream(state, RESOLVED) == Outcome(state, reply_on=deck)
