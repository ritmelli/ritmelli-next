from ritmelli.features.autoplay.on_similar_asked import similar_asked
from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import StopAnalysis
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import FindSimilar

DECK = PlaybackState(Track("youtube:abcdefghijk", "Video"), "playing")


def test_a_video_on_the_deck_stops_the_measure_in_flight_and_waits() -> None:
    deck = State().put(DECK).put(AutoplayState(analyzing="youtube:similar0001"))
    asked = FindSimilar("youtube:abcdefghijk", 50, 60.0, 600.0, lane="autoplay.similar")
    stop = StopAnalysis(lane="autoplay.tempo")
    wait = Wait(31.0, lane="autoplay.tempo")
    assert similar_asked(deck, SimilarAsked()) == Outcome(
        deck.put(AutoplayState()), effects=(asked, stop, wait)
    )


def test_with_autoplay_off_nothing_is_asked_and_nothing_waits() -> None:
    off = State().put(DECK).put(AutoplayState(on=False))
    assert similar_asked(off, SimilarAsked()) == Outcome(off)
