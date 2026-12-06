import pytest

from ritmelli.features.autoplay.on_resolved import resolved
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import AnalyzeTrack
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import Resolve, Resolved

VIDEO = "youtube:deck0000001"
LANE = "autoplay.tempo"
STREAM = "https://a.example/s"
DECK = State().put(PlaybackState(Track(VIDEO, "Deck", 240.0), "playing"))
FIRST = Entry("q1", "youtube:first000001", "First", 200.0)
LATER = Entry("q2", "youtube:later000001", "Later", 210.0)
IDLE = AutoplayState(settled=True)
ASKED = AutoplayState(analyzing=VIDEO, analyzing_duration=240.0, settled=True)


@pytest.mark.parametrize(
    ("items", "duration"), [((), 200.0), ((FIRST, LATER), 200.0), ((), None)]
)
def test_the_stream_is_analyzed_with_the_duration_kept_when_it_was_asked(
    items: tuple[Entry, ...], duration: float | None
) -> None:
    measuring = AutoplayState(analyzing=FIRST.ref, analyzing_duration=duration)
    start = DECK.put(QueueState(items=items)).put(measuring)
    found = Resolved(Resolve(FIRST.ref, lane=LANE), STREAM)
    analyze = AnalyzeTrack(FIRST.ref, STREAM, duration, lane=LANE)
    assert resolved(start, found) == Outcome(start, effects=(analyze,))


def test_the_stream_of_a_queued_video_with_no_duration_is_analyzed_with_none() -> None:
    queued = Entry("q1", "youtube:nolength001", "No length")
    start = DECK.put(QueueState(items=(queued,))).put(
        AutoplayState(analyzing=queued.ref)
    )
    found = Resolved(Resolve(queued.ref, lane=LANE), "https://a.example/s")
    analyze = AnalyzeTrack(queued.ref, "https://a.example/s", None, lane=LANE)
    assert resolved(start, found) == Outcome(start, effects=(analyze,))


@pytest.mark.parametrize(
    ("transition", "measuring", "after", "effect"),
    [
        (TransitionState(stage="planning"), ASKED, IDLE, Wait(1.0, lane=LANE)),
        (TransitionState(), IDLE, ASKED, Resolve(VIDEO, lane=LANE)),
    ],
)
def test_no_analysis_while_planning_or_for_a_stream_no_longer_in_flight(
    transition: TransitionState,
    measuring: AutoplayState,
    after: AutoplayState,
    effect: Wait | Resolve,
) -> None:
    start = DECK.put(measuring).put(transition)
    found = Resolved(Resolve(VIDEO, lane=LANE), STREAM)
    assert resolved(start, found) == Outcome(start.put(after), effects=(effect,))
