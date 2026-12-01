from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.queue.ops.stream_failed import stream_failed
from ritmelli.kernel import Outcome, State, message, on
from ritmelli.sources.effects import ResolveFailed


@on(ResolveFailed)
def resolve_failed(state: State, event: ResolveFailed, /) -> Outcome[NowPlaying]:
    waiting = message(__name__, "queue.stream_refused", detail=event.reason)
    return stream_failed(state, event.reason, waiting)
