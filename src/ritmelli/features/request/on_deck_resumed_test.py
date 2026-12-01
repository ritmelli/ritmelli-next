from ritmelli.audio.effects import DeckResumed, ResumeDeck
from ritmelli.features.library.state import DeckHeard
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.request.on_deck_resumed import deck_resumed
from ritmelli.kernel import Outcome, State


def test_only_a_playing_deck_takes_the_anchor_of_the_resume() -> None:
    two = Track("shelf:r2", "Two")
    resumed = DeckResumed(ResumeDeck(), 4, 30.0)
    playing = State().put(PlaybackState(two, "playing"))
    after = State().put(PlaybackState(two, "playing", anchor=Anchor(4, 30.0)))
    paused = State().put(PlaybackState(two, "paused"))
    heard = DeckHeard("shelf:r2", 30.0, True)
    assert deck_resumed(playing, resumed) == Outcome(after, events=(heard,))
    assert deck_resumed(paused, resumed) == Outcome(paused)
