from dataclasses import replace

from ritmelli.features.playback.ops.anchored import anchored
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import State


def ended(state: State, frame: int, seconds: float, /) -> State:
    deck = replace(state[PlaybackState], status="ended")
    return anchored(state.put(deck), frame, seconds)
