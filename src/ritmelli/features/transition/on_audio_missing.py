from ritmelli.features.transition.ops.given_up import given_up
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.storage.effects import AudioMissing


@on(AudioMissing)
def audio_missing(state: State, _event: AudioMissing, /) -> Outcome[Result]:
    return given_up(state, "finding")
