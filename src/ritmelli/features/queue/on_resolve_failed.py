from typing import cast

from ritmelli.features.playback.ops.failed import failed
from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, Rejected, State, message, on
from ritmelli.sources.effects import ResolveFailed


@on(ResolveFailed)
def resolve_failed(state: State, event: ResolveFailed, /) -> Outcome[NowPlaying]:
    track = cast(Track, state[PlaybackState].track)
    refused = Rejected("queue.play_failed", title=track.title, detail=event.reason)
    said = message(__name__, refused.key, **refused.params)
    return Outcome(failed(state, said), rejected=refused)
