from ritmelli.features.library.on_audio_found import audio_found
from ritmelli.features.library.state import LibraryState
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import AnalyzeTrack
from ritmelli.ports.clock.effects import Wait
from ritmelli.storage.effects import AudioFound, FindAudio

FOUND = AudioFound(FindAudio("r1", lane="library.analyze"), "memory:shelf:r1")
ANALYZING = State().put(LibraryState(analyzing="r1"))


def test_the_file_found_opens_the_child_while_no_transition_is_planned() -> None:
    start = ANALYZING.put(TransitionState(stage="waiting"))
    analyze = AnalyzeTrack("r1", "memory:shelf:r1", lane="library.analyze")
    assert audio_found(start, FOUND) == Outcome(start, effects=(analyze,))


def test_a_file_found_while_planning_opens_no_child_and_looks_again() -> None:
    start = ANALYZING.put(TransitionState(stage="planning", qid="q2"))
    look = Wait(1.0, lane="library.analyze")
    assert audio_found(start, FOUND) == Outcome(start, effects=(look,))
