from dataclasses import replace

from ritmelli.features.playback.ops.find_stream import find_stream
from ritmelli.features.queue.state import QueueState
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, Result, State


def find_next(state: State, /) -> Outcome[Result]:
    transition, items = state[TransitionState], state[QueueState].items
    if not items:
        return Outcome(state.put(replace(transition, stage="due")))
    finding = replace(transition, stage="finding", qid=items[0].qid)
    found = find_stream(items[0].ref, "transition.next")
    return Outcome(state.put(finding), effects=(found,))
