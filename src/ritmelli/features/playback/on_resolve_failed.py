from ritmelli.features.playback.ops.no_waveform import no_waveform
from ritmelli.features.playback.ops.stream_again import stream_again
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import ResolveFailed


@on(ResolveFailed)
def resolve_failed(state: State, event: ResolveFailed, /) -> Outcome[Result]:
    return stream_again(state, event) or no_waveform(state, event.reason)
