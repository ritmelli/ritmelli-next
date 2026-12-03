from ritmelli.audio.effects import ReadPosition
from ritmelli.features.playback.ops.load import load
from ritmelli.features.queue.ops.drop_similar import drop_similar
from ritmelli.features.queue.ops.retire import retire
from ritmelli.features.queue.ops.take import take
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import Resolve
from ritmelli.storage.effects import FindAudio


def advance(
    state: State, /, qid: str | None = None
) -> tuple[State, tuple[ReadPosition, ...], Resolve | FindAudio] | None:
    items = state[QueueState].items
    if qid is None:
        qid = next((item.qid for item in items), "")
    chosen = any(item.qid == qid and not item.similar for item in items)
    taken = take(drop_similar(state) if chosen else state, qid)
    if taken is None:
        return None
    state, track = taken
    state, read = retire(state)
    state, resolve = load(state, track, 0.0, False)
    return state, read, resolve
