from ritmelli.features.queue.ops.stream_failed import stream_failed
from ritmelli.kernel import Outcome, Result, State, message, on
from ritmelli.sources.effects import ResolveFailed


@on(ResolveFailed)
def resolve_failed(state: State, event: ResolveFailed, /) -> Outcome[Result]:
    waiting = message(__name__, "queue.stream_refused", detail=event.reason)
    return stream_failed(state, event.reason, waiting)
