from ritmelli.audio.effects import WaveformFailed
from ritmelli.kernel import Outcome, Rejected, Result, State, on


@on(WaveformFailed)
def waveform_failed(state: State, event: WaveformFailed, /) -> Outcome[Result]:
    return Outcome(
        state, rejected=Rejected("playback.no_waveform", detail=event.reason)
    )
