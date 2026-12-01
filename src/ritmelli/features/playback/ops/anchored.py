from dataclasses import replace

from ritmelli.features.playback.state import Anchor, PlaybackState
from ritmelli.kernel import State


def anchored(state: State, frame: int, seconds: float, /) -> State:
    return state.put(replace(state[PlaybackState], anchor=Anchor(frame, seconds)))
