from ritmelli.features.transition.ops.prepare import prepare
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.storage.effects import AudioFound


@on(AudioFound)
def audio_found(state: State, event: AudioFound, /) -> Outcome[Result]:
    return prepare(state, f"shelf:{event.of.record}", event.stream)
