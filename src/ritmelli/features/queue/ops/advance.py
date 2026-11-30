from dataclasses import replace

from ritmelli.features.queue.ops.retire import retire
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State


def advance(state: State, /) -> tuple[State, Entry] | None:
    items = state[QueueState].items
    if not items:
        return None
    state = retire(state)
    return state.put(replace(state[QueueState], items=items[1:])), items[0]
