from dataclasses import replace

from ritmelli.features.devices.ops.wanted import wanted
from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Waited


@on(Waited)
def waited(state: State, _event: Waited, /) -> Outcome[Result]:
    if state[DevicesState].active_mic is not None:
        return Outcome(state)
    return Outcome(state, effects=(replace(wanted(state), lane="devices.retry"),))
