from ritmelli.features.library.ops.analysis_ended import analysis_ended
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.storage.effects import AudioMissing


@on(AudioMissing)
def audio_missing(state: State, event: AudioMissing, /) -> Outcome[Result]:
    return analysis_ended(state, event.of.record, None, next_listen=False)
