from dataclasses import replace

from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State


def forget(state: State, /, *refs: str) -> State:
    queue = state[QueueState]
    gone = {item.qid for item in queue.items if item.ref in refs}
    items = tuple(item for item in queue.items if item.ref not in refs)
    order = tuple(qid for qid in queue.built_order if qid not in gone)
    history = tuple(track for track in queue.history if track.ref not in refs)
    left = replace(queue, items=items, built_order=order, history=history)
    return state.put(left)
