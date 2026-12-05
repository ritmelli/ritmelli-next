from ritmelli.features.library.on_audio_missing import audio_missing
from ritmelli.features.library.state import LibraryState
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import AudioMissing, FindAudio


def test_a_missing_file_frees_the_analysis_and_is_not_asked_again() -> None:
    start = State().put(LibraryState(analyzed=("r3",), analyzing="r1"))
    missing = AudioMissing(FindAudio("r1", lane="library.analyze"))
    assert audio_missing(start, missing) == Outcome(
        start.put(LibraryState(analyzed=("r3", "r1")))
    )
