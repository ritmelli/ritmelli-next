from ritmelli.audio.effects import DeckStarted, LoadDeck
from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.queue.on_deck_started import deck_started
from ritmelli.kernel import Outcome, State


def test_the_started_deck_plays_from_the_anchor_of_the_event() -> None:
    one = Track("mock:one", "One")
    event = DeckStarted(
        LoadDeck("memory:mock:one", 30.0, False, None, lane="deck.load"), 7, 30.0
    )
    loading = State().put(PlaybackState(one, "loading", anchor=Anchor(0, 30.0)))
    playing = PlaybackState(one, "playing", anchor=Anchor(7, 30.0))
    assert deck_started(loading, event) == Outcome(
        State().put(playing), result=NowPlaying("mock:one", "One")
    )
