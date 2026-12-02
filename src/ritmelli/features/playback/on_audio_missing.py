from ritmelli.kernel import Outcome, Rejected, Result, State, on
from ritmelli.storage.effects import AudioMissing


@on(AudioMissing)
def audio_missing(state: State, _event: AudioMissing, /) -> Outcome[Result]:
    return Outcome(state, rejected=Rejected("playback.no_audio_file"))
