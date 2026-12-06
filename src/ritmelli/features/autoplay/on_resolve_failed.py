from ritmelli.features.autoplay.ops.measured import measured
from ritmelli.features.playback.ops.stream_again import stream_again
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import ResolveFailed


@on(ResolveFailed)
def resolve_failed(state: State, event: ResolveFailed, /) -> Outcome[Result]:
    return stream_again(state, event) or measured(state, event.of.ref)
