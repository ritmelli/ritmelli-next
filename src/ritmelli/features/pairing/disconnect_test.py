from ritmelli.features.pairing.disconnect import Disconnect
from ritmelli.features.pairing.state import PairingState, Phone
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.storage.effects import SavePhones
from ritmelli.testing import run


def test_the_disconnected_phone_leaves_the_saved_list_and_the_code_stays() -> None:
    at = "2026-01-01T00:00:00+00:00"
    one = Phone("a1b2c3d4", "Android · Chrome", at, at, "a1b2c3d4e5")
    two = Phone("f6e5d4c3", "iPhone · Safari", at, at, "f6e5d4c3b2")
    paired = PairingState(phones=(one, two), code="123456")
    assert run(paired, Disconnect("a1b2c3d4")) == Outcome(
        State().put(PairingState(phones=(two,), code="123456")),
        effects=(SavePhones((two,)),),
    )


def test_a_phone_that_is_not_paired_refuses_and_changes_nothing() -> None:
    at = "2026-01-01T00:00:00+00:00"
    paired = PairingState(phones=(Phone("f6e5d4c3", "iPhone", at, at, "f6e5"),))
    assert run(paired, Disconnect("a1b2c3d4")) == Outcome(
        State().put(paired), rejected=Rejected("pairing.already_disconnected")
    )
