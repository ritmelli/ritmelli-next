from dataclasses import replace

from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Constant, State

HISTORY = Constant(50, "tracks", why="As many tracks back as v0.7.0 keeps.")


def retire(state: State, /) -> State:
    queue, track = state[QueueState], state[PlaybackState].track
    if track is None:
        return state
    history = (*queue.history, track)[-int(HISTORY) :]
    return state.put(replace(queue, history=history))
