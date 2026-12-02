from ritmelli.features.playback.ops.draw_waveform import draw_waveform
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import Resolved


@on(Resolved)
def resolved(state: State, event: Resolved, /) -> Outcome[Result]:
    return draw_waveform(state, event.stream)
