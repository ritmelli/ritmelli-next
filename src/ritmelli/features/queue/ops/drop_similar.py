from dataclasses import replace

from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State


def drop_similar(state: State, /) -> State:
    queue = state[QueueState]
    similar = {item.qid for item in queue.items if item.similar}
    items = tuple(item for item in queue.items if not item.similar)
    order = tuple(qid for qid in queue.built_order if qid not in similar)
    return state.put(replace(queue, items=items, built_order=order))
