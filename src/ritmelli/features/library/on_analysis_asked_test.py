from ritmelli.features.library.on_analysis_asked import analysis_asked
from ritmelli.features.library.state import AnalysisAsked, LibraryState, Record
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import FindAudio

ONE = Record("r1", "One", 200.0, None, None, None, "2000-01-01T00:00:00")


def test_the_record_the_autoplay_asks_for_is_held_and_its_file_asked() -> None:
    start = State().put(LibraryState(shelf=(ONE,)))
    held = start.put(LibraryState(shelf=(ONE,), analyzing="r1"))
    find = FindAudio("r1", lane="library.analyze")
    assert analysis_asked(start, AnalysisAsked(ONE)) == Outcome(held, effects=(find,))
