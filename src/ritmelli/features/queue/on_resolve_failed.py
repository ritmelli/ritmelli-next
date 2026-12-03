from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.stream_failed import stream_failed
from ritmelli.features.queue.ops.went_on import went_on
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Outcome, Result, State, message, on
from ritmelli.sources.effects import ResolveFailed


@on(ResolveFailed)
def resolve_failed(state: State, event: ResolveFailed, /) -> Outcome[Result]:
    track = state[PlaybackState].track
    if track is not None and track.ref == state[QueueState].retrying:
        went = went_on(state)
        if went is not None:
            return went
    waiting = message(__name__, "queue.stream_refused", detail=event.reason)
    return stream_failed(state, event.reason, waiting)
