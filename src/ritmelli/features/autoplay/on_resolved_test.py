import pytest

from ritmelli.features.autoplay.on_resolved import resolved
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import QueueState
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import AnalyzeTrack
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import Resolve, Resolved

VIDEO = "youtube:deck0000001"
LANE = "autoplay.tempo"
DECK = State().put(PlaybackState(Track(VIDEO, "Deck", 240.0), "playing"))
LEFT = Track("youtube:left0000001", "Left", 200.0)


@pytest.mark.parametrize(("video", "duration"), [(VIDEO, 240.0), (LEFT.ref, 200.0)])
def test_the_stream_of_the_video_is_analyzed_even_once_it_left_the_deck(
    video: str, duration: float
) -> None:
    start = DECK.put(QueueState(history=(LEFT,))).put(AutoplayState(analyzing=video))
    found = Resolved(Resolve(video, lane=LANE), "https://a.example/s")
    analyze = AnalyzeTrack(video, "https://a.example/s", duration, lane=LANE)
    assert resolved(start, found) == Outcome(start, effects=(analyze,))


@pytest.mark.parametrize(
    ("video", "transition", "asked", "effect"),
    [
        (LEFT.ref, TransitionState(stage="planning"), LEFT.ref, Wait(1.0, lane=LANE)),
        ("youtube:gone0000001", TransitionState(), VIDEO, Resolve(VIDEO, lane=LANE)),
    ],
)
def test_no_analysis_while_planning_or_for_a_video_that_left_the_queue_and_history(
    video: str, transition: TransitionState, asked: str | None, effect: Wait | Resolve
) -> None:
    measuring = AutoplayState(analyzing=video, settled=True)
    start = DECK.put(QueueState(history=(LEFT,))).put(measuring).put(transition)
    found = Resolved(Resolve(video, lane=LANE), "https://a.example/s")
    after = start.put(AutoplayState(analyzing=asked, settled=True))
    assert resolved(start, found) == Outcome(after, effects=(effect,))
