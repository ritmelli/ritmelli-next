from ritmelli.features.queue.state import QueueState
from ritmelli.features.transition.state import NextChanged
from ritmelli.kernel import State


def _first(state: State, /) -> str | None:
    return next((entry.qid for entry in state[QueueState].items), None)


def next_changed(before: State, after: State, /) -> tuple[NextChanged, ...]:
    return () if _first(before) == _first(after) else (NextChanged(),)
