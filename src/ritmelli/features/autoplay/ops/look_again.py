from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.kernel import Outcome, Result, State


def look_again(state: State, /) -> Outcome[Result]:
    if state[AutoplayState].analyzing is not None:
        return Outcome(state)
    return ask_tempo(state)
