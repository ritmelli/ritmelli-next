import pytest

from ritmelli.features.library.on_resolved import resolved
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import AnalyzeTrack
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import Resolve, Resolved

ONE = Record("r1", "One", 200.0, "video000001", None, None, "2000-01-01")
UNTIMED = Record("r1", "One", None, "video000001", None, None, "2000-01-01")
ZERO = Record("r1", "One", 0.0, "video000001", None, None, "2000-01-01")
ANSWER = Resolved(Resolve("youtube:video000001", lane="library.analyze"), "https://s")


@pytest.mark.parametrize(
    ("shelf", "transition"),
    [((ONE,), TransitionState(stage="planning")), ((), TransitionState())],
)
def test_no_analysis_while_planning_or_for_a_record_that_left_the_shelf(
    shelf: tuple[Record, ...], transition: TransitionState
) -> None:
    start = State().put(LibraryState(shelf, analyzing="r1")).put(transition)
    again = Wait(1.0, lane="library.analyze")
    assert resolved(start, ANSWER) == Outcome(start, effects=(again,))


@pytest.mark.parametrize(
    ("track", "items", "given", "duration"),
    [
        (Track("youtube:video000001", "One", 300.0), (), 213.0, 300.0),
        (None, (Entry("q1", "youtube:video000001", "One", 250.0),), None, 250.0),
        (Track("youtube:video000002", "Two", 300.0), (), 213.0, 213.0),
    ],
)
def test_a_record_with_no_duration_takes_the_one_of_its_video_queued_or_resolved(
    track: Track | None,
    items: tuple[Entry, ...],
    given: float | None,
    duration: float | None,
) -> None:
    start = (
        State()
        .put(LibraryState((UNTIMED,), analyzing="r1"))
        .put(PlaybackState(track))
        .put(QueueState(items))
    )
    answer = Resolved(ANSWER.of, ANSWER.stream, duration=given)
    analyze = AnalyzeTrack("r1", "https://s", duration, lane="library.analyze")
    assert resolved(start, answer) == Outcome(start, effects=(analyze,))


def test_a_record_and_its_video_of_0_s_are_analyzed_with_no_duration() -> None:
    deck = PlaybackState(Track("youtube:video000001", "One", 0.0))
    start = State().put(LibraryState((ZERO,), analyzing="r1")).put(deck)
    analyze = AnalyzeTrack("r1", "https://s", None, lane="library.analyze")
    assert resolved(start, ANSWER) == Outcome(start, effects=(analyze,))
