from ritmelli.features.playback.ops.failed import failed
from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Outcome, Rejected, State, message, on
from ritmelli.sources.effects import ResolveFailed


@on(ResolveFailed)
def resolve_failed(state: State, event: ResolveFailed, /) -> Outcome[NowPlaying]:
    track = state[PlaybackState].track
    if track is None:
        return Outcome(state)
    refused = Rejected("queue.play_failed", title=track.title, reason=event.reason)
    said = message(__name__, refused.key, **refused.params)
    return Outcome(failed(state, said), rejected=refused)
