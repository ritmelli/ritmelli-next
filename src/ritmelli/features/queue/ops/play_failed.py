from ritmelli.features.playback.ops.failed import failed
from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.transition.state import DeckChanged
from ritmelli.kernel import Outcome, Rejected, State, message


def play_failed(state: State, key: str, /, **params: str) -> Outcome[NowPlaying]:
    track = state[PlaybackState].track
    if track is None:
        return Outcome(state)
    refused = Rejected(key, title=track.title, **params)
    said = message(__name__, refused.key, **refused.params)
    changed = (DeckChanged(moved=True),)
    return Outcome(failed(state, said), events=changed, rejected=refused)
