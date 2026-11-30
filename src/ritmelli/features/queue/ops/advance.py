from dataclasses import replace

from ritmelli.features.playback.ops.load import load
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Constant, State
from ritmelli.sources.effects import Resolve

HISTORY = Constant(50, "tracks", why="As many tracks back as v0.7.0 keeps.")


def advance(state: State, /, qid: str | None = None) -> tuple[State, Resolve] | None:
    queue = state[QueueState]
    picked = [item for item in queue.items if qid is None or item.qid == qid]
    if not picked:
        return None
    entry = picked[0]
    track = state[PlaybackState].track
    history = queue.history if track is None else (*queue.history, track)
    items = tuple(item for item in queue.items if item.qid != entry.qid)
    left = replace(queue, items=items, history=history[-int(HISTORY) :])
    return load(state.put(left), Track(entry.ref, entry.title))
