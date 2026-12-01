from hashlib import sha256

from ritmelli.features.pairing.state import PairingState, Phone
from ritmelli.kernel import Role, State
from ritmelli.kernel.state import visible


def test_the_pc_sees_the_key_hash_and_the_misses_and_the_phone_sees_none() -> None:
    key_hash = sha256(b"key").hexdigest()
    at = "2000-01-01T00:00:00"
    phone = Phone(key_hash[:8], "Android", at, at, key_hash)
    state = State().put(PairingState((phone,), misses=2))
    pairing = visible(state, Role.PC)["pairing"]
    assert (pairing["phones"], pairing["misses"]) == ((phone,), 2)
    assert visible(state, Role.PHONE) == {"pairing": {}}
