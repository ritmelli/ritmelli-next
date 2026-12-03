from ritmelli.features.autoplay.on_similar_asked import similar_asked
from ritmelli.features.autoplay.state import SimilarAsked
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import FindSimilar


def test_a_video_that_starts_on_the_deck_asks_for_its_similar_tracks() -> None:
    deck = State().put(PlaybackState(Track("youtube:abcdefghijk", "Video"), "playing"))
    asked = FindSimilar("youtube:abcdefghijk", 50, 60.0, 600.0, lane="autoplay.similar")
    assert similar_asked(deck, SimilarAsked()) == Outcome(deck, effects=(asked,))
