from ritmelli.audio.effects import DeckStarted, LoadDeck
from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.on_deck_started import deck_started
from ritmelli.kernel import Outcome, State


def test_the_started_deck_plays_and_gives_the_track_that_plays() -> None:
    one = Track("mock:one", "One")
    event = DeckStarted(
        LoadDeck("memory:mock:one", 0.0, False, None, lane="deck.load"), 0, 0.0
    )
    loading = State().put(PlaybackState(one, "loading"))
    assert deck_started(loading, event) == Outcome(
        State().put(PlaybackState(one, "playing")), result=NowPlaying("mock:one", "One")
    )
