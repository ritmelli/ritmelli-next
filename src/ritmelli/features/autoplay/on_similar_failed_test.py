from ritmelli.features.autoplay.on_similar_failed import similar_failed
from ritmelli.features.autoplay.on_waited import waited
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.sources.effects import FindSimilar, SimilarFailed

VIDEO = "youtube:deck0000001"
ON = State().put(PlaybackState(Track(VIDEO, "Deck", 240.0), "playing"))
OFF = ON.put(AutoplayState(on=False))
ASKED = FindSimilar(VIDEO, 50, 60.0, 600.0, lane="autoplay.similar")
FAILED = SimilarFailed(ASKED, "no network")
AGAIN = Wait(60.0, lane="autoplay.similar")
MINUTE = Waited(AGAIN, "2026-01-01T00:01:00+00:00")
ASKING = ON.put(AutoplayState(asking_similar=True))


def test_a_failed_search_waits_60_s_on_its_lane_then_asks_again() -> None:
    answered = ON.put(AutoplayState())
    assert similar_failed(ASKING, FAILED) == Outcome(answered, effects=(AGAIN,))
    assert waited(answered, MINUTE) == Outcome(ASKING, effects=(ASKED,))


def test_with_autoplay_off_at_the_failure_no_wait_is_armed() -> None:
    asking_off = OFF.put(AutoplayState(on=False, asking_similar=True))
    assert similar_failed(asking_off, FAILED) == Outcome(OFF)
