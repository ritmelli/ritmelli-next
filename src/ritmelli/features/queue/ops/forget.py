from dataclasses import replace

from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State


def forget(state: State, ref: str, /) -> State:
    queue = state[QueueState]
    gone = {item.qid for item in queue.items if item.ref == ref}
    items = tuple(item for item in queue.items if item.ref != ref)
    order = tuple(qid for qid in queue.built_order if qid not in gone)
    history = tuple(track for track in queue.history if track.ref != ref)
    left = replace(queue, items=items, built_order=order, history=history)
    return state.put(left)
