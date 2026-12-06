from dataclasses import replace

from ritmelli.audio.effects import LoadDeck, PrepareTransition
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.ops.lufs_of import lufs_of
from ritmelli.features.library.state import LibraryState
from ritmelli.features.queue.state import QueueState
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, Result, State
from ritmelli.ports.analysis.effects import StopAnalysis


def prepare(state: State, ref: str, stream: str, /) -> Outcome[Result]:
    transition = state[TransitionState]
    first = next((entry.ref for entry in state[QueueState].items), None)
    if transition.stage != "finding" or first != ref:
        return Outcome(state)
    load = LoadDeck(stream, 0.0, False, lufs_of(state, ref))
    planning = replace(transition, stage="planning")
    preparing = PrepareTransition(load, lane="transition.plan")
    busy = (
        state[LibraryState].analyzing is not None
        or state[AutoplayState].analyzing is not None
    )
    stop = (StopAnalysis(),) if busy else ()
    return Outcome(state.put(planning), effects=(*stop, preparing))
