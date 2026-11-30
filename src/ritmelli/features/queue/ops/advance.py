from dataclasses import replace

from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Constant, State

HISTORY = Constant(50, "tracks", why="As many tracks back as v0.7.0 keeps.")


def advance(state: State, /, qid: str | None = None) -> tuple[State, Entry] | None:
    queue = state[QueueState]
    picked = [item for item in queue.items if qid is None or item.qid == qid]
    if not picked:
        return None
    entry = picked[0]
    track = state[PlaybackState].track
    history = queue.history if track is None else (*queue.history, track)
    items = tuple(item for item in queue.items if item.qid != entry.qid)
    left = replace(queue, items=items, history=history[-int(HISTORY) :])
    return state.put(left), entry
