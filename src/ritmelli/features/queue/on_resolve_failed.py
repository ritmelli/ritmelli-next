from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.queue.ops.stream_failed import stream_failed
from ritmelli.kernel import Outcome, State, on
from ritmelli.sources.effects import ResolveFailed


@on(ResolveFailed)
def resolve_failed(state: State, event: ResolveFailed, /) -> Outcome[NowPlaying]:
    return stream_failed(state, event.reason)
