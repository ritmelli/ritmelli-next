from ritmelli.audio.effects import FileReleased
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.storage.effects import AudioReleased


@on(FileReleased)
def file_released(state: State, event: FileReleased, /) -> Outcome[Result]:
    return Outcome(state, effects=(AudioReleased(event.stream),))
