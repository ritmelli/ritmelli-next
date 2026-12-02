from ritmelli.audio.effects import DrawWaveform
from ritmelli.kernel import Outcome, Result, State


def draw_waveform(state: State, stream: str, /) -> Outcome[Result]:
    return Outcome(state, reply_on=DrawWaveform(stream, lane="playback.waveform"))
