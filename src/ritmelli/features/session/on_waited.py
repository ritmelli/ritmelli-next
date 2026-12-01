from ritmelli.features.mix.ops.ducked import ducked
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Waited

OFF = 0


@on(Waited)
def waited(state: State, _event: Waited, /) -> Outcome[Result]:
    return Outcome(ducked(state, OFF, OFF))
