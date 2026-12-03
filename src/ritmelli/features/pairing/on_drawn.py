from dataclasses import dataclass, replace

from ritmelli.features.pairing.ops.hashed import hashed
from ritmelli.features.pairing.ops.shown import Pairing, shown
from ritmelli.features.pairing.state import PairingState, Phone
from ritmelli.kernel import Constant, Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait
from ritmelli.ports.secret.effects import Drawn
from ritmelli.storage.effects import SavePhones

VALID = Constant(
    300.0, "s", why="Someone who once saw the screen could pair a phone long after."
)


@dataclass(frozen=True)
class Paired(Result):
    id: str
    key: str


@on(Drawn)
def drawn(state: State, event: Drawn, /) -> Outcome[Paired | Pairing]:
    pairing = state[PairingState]
    if event.of.kind == "code":
        fresh = replace(pairing, code=event.value, misses=0, burned=False)
        wait = Wait(VALID, lane="pairing.code")
        return Outcome(state.put(fresh), effects=(wait,), result=shown(fresh))
    key_hash = hashed(event.value)
    phone = Phone(key_hash[:8], event.of.tag, event.at, event.at, key_hash)
    paired = replace(pairing, phones=(*pairing.phones, phone))
    return Outcome(
        state.put(paired),
        effects=(SavePhones(paired.phones),),
        result=Paired(phone.id, event.value),
    )
