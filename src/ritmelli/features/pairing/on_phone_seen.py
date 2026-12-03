from dataclasses import replace

from ritmelli.features.pairing.state import PairingState, PhoneSeen
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.storage.effects import SavePhones


@on(PhoneSeen)
def phone_seen(state: State, event: PhoneSeen, /) -> Outcome[Result]:
    pairing = state[PairingState]
    phones = tuple(
        replace(phone, seen=event.at) if phone.id == event.id else phone
        for phone in pairing.phones
    )
    return Outcome(
        state.put(replace(pairing, phones=phones)), effects=(SavePhones(phones),)
    )
