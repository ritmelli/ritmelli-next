from dataclasses import replace

from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Constant, State

HISTORY = Constant(50, "tracks", why="As many tracks back as v0.7.0 keeps.")


def advance(state: State, /) -> tuple[State, Entry] | None:
    queue = state[QueueState]
    if not queue.items:
        return None
    track = state[PlaybackState].track
    history = queue.history if track is None else (*queue.history, track)
    left = replace(queue, items=queue.items[1:], history=history[-int(HISTORY) :])
    return state.put(left), queue.items[0]
