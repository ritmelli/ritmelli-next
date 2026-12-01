from dataclasses import dataclass, replace

from ritmelli.features.pairing.ops.hashed import hashed
from ritmelli.features.pairing.state import PairingState, Phone
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.secret.effects import Drawn


@dataclass(frozen=True)
class Paired(Result):
    id: str
    key: str


@on(Drawn)
def drawn(state: State, event: Drawn, /) -> Outcome[Paired]:
    key_hash = hashed(event.value)
    phone = Phone(key_hash[:8], event.of.tag, event.at, event.at, key_hash)
    pairing = state[PairingState]
    paired = replace(pairing, phones=(*pairing.phones, phone))
    return Outcome(state.put(paired), result=Paired(phone.id, event.value))
