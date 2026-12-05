from dataclasses import replace

from ritmelli.audio.effects import LoadDeck, PrepareTransition
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.ops.played import played
from ritmelli.features.library.state import LibraryState
from ritmelli.features.queue.state import QueueState
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, Result, State
from ritmelli.ports.analysis.effects import StopAnalysis


def prepare(state: State, ref: str, stream: str, /) -> Outcome[Result]:
    transition, record = state[TransitionState], played(state, ref)
    first = next((entry.ref for entry in state[QueueState].items), None)
    if transition.stage != "finding" or first != ref:
        return Outcome(state)
    lufs = None if record is None else record.lufs
    load = LoadDeck(stream, 0.0, False, lufs)
    planning = replace(transition, stage="planning")
    preparing = PrepareTransition(load, lane="transition.plan")
    busy = (
        state[LibraryState].analyzing is not None
        or state[AutoplayState].analyzing is not None
    )
    stop = (StopAnalysis(),) if busy else ()
    return Outcome(state.put(planning), effects=(*stop, preparing))
