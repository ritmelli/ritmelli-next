from dataclasses import replace

from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State


def numbered(state: State, entry: Entry, /) -> tuple[State, Entry]:
    queue = state[QueueState]
    counted = replace(queue, next_qid=queue.next_qid + 1)
    return state.put(counted), replace(entry, qid=f"q{queue.next_qid}")
