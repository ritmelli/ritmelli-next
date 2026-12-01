from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.queue.ops.play_failed import play_failed
from ritmelli.kernel import Outcome, State, on
from ritmelli.sources.effects import ResolveFailed


@on(ResolveFailed)
def resolve_failed(state: State, event: ResolveFailed, /) -> Outcome[NowPlaying]:
    return play_failed(state, "queue.play_failed", detail=event.reason)
