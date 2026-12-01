from dataclasses import replace

from ritmelli.features.playback.ops.load import load
from ritmelli.features.playback.state import Track
from ritmelli.features.queue.ops.retire import retire
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import Resolve
from ritmelli.storage.effects import FindAudio


def advance(
    state: State, /, qid: str | None = None
) -> tuple[State, Resolve | FindAudio] | None:
    queue = state[QueueState]
    picked = [item for item in queue.items if qid is None or item.qid == qid]
    if not picked:
        return None
    entry = picked[0]
    items = tuple(item for item in queue.items if item.qid != entry.qid)
    order = tuple(each for each in queue.built_order if each != entry.qid)
    state = retire(state)
    left = replace(state[QueueState], items=items, built_order=order)
    track = Track(entry.ref, entry.title, entry.duration, entry.channel, entry.thumb)
    return load(state.put(left), track, 0.0, False)
