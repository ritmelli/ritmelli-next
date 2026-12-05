from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Waited


@on(Waited)
def waited(state: State, _event: Waited, /) -> Outcome[Result]:
    return ask_tempo(state)
