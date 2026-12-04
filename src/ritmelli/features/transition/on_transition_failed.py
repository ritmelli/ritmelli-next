from ritmelli.audio.effects import TransitionFailed
from ritmelli.features.transition.ops.given_up import given_up
from ritmelli.kernel import Outcome, Result, State, on


@on(TransitionFailed)
def transition_failed(state: State, _event: TransitionFailed, /) -> Outcome[Result]:
    return given_up(state, "planning")
