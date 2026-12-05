from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Waited


@on(Waited)
def waited(state: State, _event: Waited, /) -> Outcome[Result]:
    return ask_tempo(state.put(replace(state[AutoplayState], settled=True)))
