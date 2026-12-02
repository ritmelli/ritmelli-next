from ritmelli.audio.effects import FileReleased
from ritmelli.features.library.on_file_released import file_released
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import AudioReleased


def test_each_file_the_sound_lets_go_of_goes_to_the_storage_with_its_stream() -> None:
    released = FileReleased("library/fixture0001.webm")
    assert file_released(State(), released) == Outcome(
        State(), effects=(AudioReleased("library/fixture0001.webm"),)
    )
