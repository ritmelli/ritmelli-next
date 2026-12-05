import pytest

from ritmelli.features.library.on_audio_found import audio_found
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import AnalyzeTrack
from ritmelli.storage.effects import AudioFound, AudioReleased, FindAudio

FOUND = AudioFound(FindAudio("r1", lane="library.analyze"), "memory:shelf:r1")
ANALYZING = State().put(LibraryState(analyzing="r1"))
ONE = Record("r1", "One", 200.0, None, None, None, "2000-01-01T00:00:00")


def test_the_file_found_opens_the_child_while_no_transition_is_planned() -> None:
    start = ANALYZING.put(TransitionState(stage="waiting"))
    analyze = AnalyzeTrack("r1", "memory:shelf:r1", lane="library.analyze")
    assert audio_found(start, FOUND) == Outcome(start, effects=(analyze,))


@pytest.mark.parametrize(
    ("shelf", "released"),
    [((ONE,), ()), ((), (AudioReleased("memory:shelf:r1"),))],
)
def test_a_file_found_while_planning_opens_no_child_and_frees_the_analysis(
    shelf: tuple[Record, ...], released: tuple[AudioReleased, ...]
) -> None:
    start = State().put(TransitionState(stage="planning", qid="q2"))
    found = audio_found(start.put(LibraryState(shelf, analyzing="r1")), FOUND)
    assert found == Outcome(start.put(LibraryState(shelf)), effects=released)
