from dataclasses import replace

from ritmelli.audio.effects import DropTransition, TransitionPlanned
from ritmelli.features.queue.state import QueueState
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, Result, State, on


@on(TransitionPlanned)
def transition_planned(state: State, event: TransitionPlanned, /) -> Outcome[Result]:
    transition, items = state[TransitionState], state[QueueState].items
    first = items[0].qid if items else None
    if transition.stage != "planning" or first != transition.qid:
        return Outcome(state, effects=(DropTransition(),))
    kept = replace(transition, coming=event.plan, stage="armed")
    return Outcome(state.put(kept))
