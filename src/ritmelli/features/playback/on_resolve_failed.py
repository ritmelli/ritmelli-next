from ritmelli.features.playback.ops.no_waveform import no_waveform
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import ResolveFailed


@on(ResolveFailed)
def resolve_failed(state: State, event: ResolveFailed, /) -> Outcome[Result]:
    return no_waveform(state, event.reason)
