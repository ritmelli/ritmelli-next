from typing import cast

from ritmelli.audio.effects import DeckFailed
from ritmelli.features.playback.ops.failed import failed
from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, Rejected, State, message, on


@on(DeckFailed)
def deck_failed(state: State, event: DeckFailed, /) -> Outcome[NowPlaying]:
    track = cast(Track, state[PlaybackState].track)
    refused = Rejected("queue.play_failed", title=track.title, detail=event.reason)
    said = message(__name__, refused.key, **refused.params)
    return Outcome(failed(state, said), rejected=refused)
