from ritmelli.features.autoplay.on_similar_asked import similar_asked
from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import StopAnalysis
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import FindSimilar

DECK = PlaybackState(Track("youtube:abcdefghijk", "Video"), "playing")
ASKED = FindSimilar("youtube:abcdefghijk", 50, 60.0, 600.0, lane="autoplay.similar")
WAIT = Wait(31.0, lane="autoplay.tempo")
MEASURING = AutoplayState(analyzing="youtube:similar0001", settled=True)
NEW_TRACK = SimilarAsked(new_track=True)


def test_a_new_track_on_the_deck_stops_the_measure_in_flight_and_waits_again() -> None:
    deck = State().put(DECK).put(MEASURING)
    stop = StopAnalysis(lane="autoplay.tempo")
    assert similar_asked(deck, NEW_TRACK) == Outcome(
        deck.put(AutoplayState()), effects=(ASKED, stop, WAIT)
    )


def test_with_autoplay_off_nothing_is_asked_and_the_wait_still_counts() -> None:
    off = State().put(DECK).put(AutoplayState(on=False, settled=True))
    after = off.put(AutoplayState(on=False))
    assert similar_asked(off, NEW_TRACK) == Outcome(after, effects=(WAIT,))


def test_a_removed_similar_entry_or_a_clear_keeps_the_measure_and_the_wait() -> None:
    deck = State().put(DECK).put(MEASURING)
    assert similar_asked(deck, SimilarAsked()) == Outcome(deck, effects=(ASKED,))
