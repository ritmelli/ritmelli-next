from dataclasses import replace

from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Message, State


def errored(state: State, error: Message | None, /) -> State:
    return state.put(replace(state[PlaybackState], error=error))
