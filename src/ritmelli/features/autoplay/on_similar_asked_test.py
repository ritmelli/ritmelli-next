from ritmelli.features.autoplay.on_similar_asked import similar_asked
from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import FindSimilar

DECK = PlaybackState(Track("youtube:abcdefghijk", "Video"), "playing")
ASKED = FindSimilar("youtube:abcdefghijk", 50, 60.0, 600.0, lane="autoplay.similar")
WAIT = Wait(31.0, lane="autoplay.settle")
MEASURING = AutoplayState(analyzing="youtube:similar0001", settled=True)
NEW_TRACK = SimilarAsked(new_track=True)


def test_a_new_track_waits_again_and_the_measure_in_flight_goes_on() -> None:
    deck = State().put(DECK).put(MEASURING)
    after = deck.put(AutoplayState(analyzing=MEASURING.analyzing))
    assert similar_asked(deck, NEW_TRACK) == Outcome(after, effects=(ASKED, WAIT))


def test_with_autoplay_off_nothing_is_asked_and_the_wait_still_counts() -> None:
    off = State().put(DECK).put(AutoplayState(on=False))
    assert similar_asked(off, NEW_TRACK) == Outcome(off, effects=(WAIT,))


def test_a_removed_similar_entry_or_a_clear_keeps_the_measure_and_the_wait() -> None:
    deck = State().put(DECK).put(MEASURING)
    assert similar_asked(deck, SimilarAsked()) == Outcome(deck, effects=(ASKED,))
