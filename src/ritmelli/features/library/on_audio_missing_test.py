from ritmelli.features.library.on_audio_missing import audio_missing
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import AudioMissing, FindAudio

ONE = Record("r1", "One", 200.0, None, None, None, "2000-01-01T00:00:00")


def test_a_missing_file_frees_the_analysis_and_is_not_asked_again() -> None:
    start = State().put(LibraryState((ONE,), analyzed=("r3",), analyzing="r1"))
    missing = AudioMissing(FindAudio("r1", lane="library.analyze"))
    assert audio_missing(start, missing) == Outcome(
        start.put(LibraryState((ONE,), analyzed=("r3", "r1")))
    )
