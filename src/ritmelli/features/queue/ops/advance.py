from ritmelli.features.playback.ops.load import load
from ritmelli.features.queue.ops.retire import retire
from ritmelli.features.queue.ops.take import take
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import Resolve
from ritmelli.storage.effects import FindAudio


def advance(
    state: State, /, qid: str | None = None
) -> tuple[State, Resolve | FindAudio] | None:
    if qid is None:
        qid = next((item.qid for item in state[QueueState].items), "")
    taken = take(state, qid)
    if taken is None:
        return None
    state, track = taken
    return load(retire(state), track, 0.0, False)
