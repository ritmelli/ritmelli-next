from ritmelli.features.queue.ops.deleted import deleted
from ritmelli.kernel import State


def video_left(state: State, ref: str, /) -> str:
    return f"youtube:{ref.removeprefix('shelf:')}" if deleted(state, ref) else ref
