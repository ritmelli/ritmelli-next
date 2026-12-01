from dataclasses import replace

from ritmelli.features.pairing.state import PairingState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Waited


@on(Waited)
def waited(state: State, _event: Waited, /) -> Outcome[Result]:
    return Outcome(state.put(replace(state[PairingState], code=None)))
