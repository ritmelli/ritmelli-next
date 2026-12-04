from dataclasses import replace

from ritmelli.audio.effects import LoadDeck, PrepareTransition
from ritmelli.features.library.ops.played import played
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, Result, State


def prepare(state: State, ref: str, stream: str, /) -> Outcome[Result]:
    transition, record = state[TransitionState], played(state, ref)
    if transition.stage != "finding":
        return Outcome(state)
    lufs = None if record is None else record.lufs
    load = LoadDeck(stream, 0.0, False, lufs)
    planning = replace(transition, stage="planning")
    preparing = PrepareTransition(load, lane="transition.plan")
    return Outcome(state.put(planning), effects=(preparing,))
