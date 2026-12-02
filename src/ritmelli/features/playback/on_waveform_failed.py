from ritmelli.audio.effects import WaveformFailed
from ritmelli.features.playback.ops.no_waveform import no_waveform
from ritmelli.kernel import Outcome, Result, State, on


@on(WaveformFailed)
def waveform_failed(state: State, event: WaveformFailed, /) -> Outcome[Result]:
    return no_waveform(state, event.reason)
