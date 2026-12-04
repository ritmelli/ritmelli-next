from ritmelli.features.playback.ops.positioned import positioned
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.transition.tuning import PREPARE_S
from ritmelli.kernel import State


def possible(state: State, /) -> float | None:
    track = positioned(state)
    if track is None or track.duration is None or state[PlaybackState].repeat:
        return None
    return max(0.0, track.duration - PREPARE_S)
