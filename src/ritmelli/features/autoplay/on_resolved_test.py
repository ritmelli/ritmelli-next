import pytest

from ritmelli.features.autoplay.on_resolved import resolved
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import AnalyzeTrack
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import Resolve, Resolved

VIDEO = "youtube:deck0000001"
LANE = "autoplay.tempo"
DECK = State().put(PlaybackState(Track(VIDEO, "Deck", 240.0), "playing"))


def test_the_stream_of_the_video_is_analyzed_with_its_duration() -> None:
    start = DECK.put(AutoplayState(analyzing=VIDEO))
    stream = Resolved(Resolve(VIDEO, lane=LANE), "https://a.example/s")
    analyze = AnalyzeTrack(VIDEO, "https://a.example/s", 240.0, lane=LANE)
    assert resolved(start, stream) == Outcome(start, effects=(analyze,))


@pytest.mark.parametrize(
    ("video", "transition", "asked", "effect"),
    [
        (VIDEO, TransitionState(stage="planning"), None, Wait(1.0, lane=LANE)),
        ("youtube:gone0000001", TransitionState(), VIDEO, Resolve(VIDEO, lane=LANE)),
    ],
)
def test_no_analysis_while_planning_or_for_a_video_that_left_the_deck_and_queue(
    video: str, transition: TransitionState, asked: str | None, effect: Wait | Resolve
) -> None:
    start = DECK.put(AutoplayState(analyzing=video)).put(transition)
    stream = Resolved(Resolve(video, lane=LANE), "https://a.example/s")
    after = start.put(AutoplayState(analyzing=asked))
    assert resolved(start, stream) == Outcome(after, effects=(effect,))
