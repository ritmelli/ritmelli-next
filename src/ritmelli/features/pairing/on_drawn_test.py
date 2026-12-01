from ritmelli.features.pairing.on_drawn import Paired, drawn
from ritmelli.features.pairing.state import PairingState, Phone
from ritmelli.kernel import Outcome, State
from ritmelli.ports.secret.effects import Draw, Drawn

KEY_HASH = "0e8e958f80db381f5f07b41c1eff87c548bbc36c39d22d67bc582c183e7a29b3"


def test_a_drawn_key_adds_a_phone_by_the_sha256_of_the_key_and_replies_it() -> None:
    at = "2026-01-01T00:00:00+00:00"
    first = Phone("a1b2c3d4", "iPhone · Safari", at, at, "a1b2c3d4")
    event = Drawn(Draw("key", "Android · Chrome"), "mock-key-1", at)
    added = Phone("0e8e958f", "Android · Chrome", at, at, KEY_HASH)
    assert drawn(State().put(PairingState((first,))), event) == Outcome(
        State().put(PairingState((first, added))),
        result=Paired("0e8e958f", "mock-key-1"),
    )
