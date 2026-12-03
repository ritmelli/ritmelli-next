from ritmelli.features.pairing.on_phone_seen import phone_seen
from ritmelli.features.pairing.state import PairingState, Phone, PhoneSeen
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import SavePhones


def test_the_phone_seen_takes_the_time_and_the_list_with_the_other_is_saved() -> None:
    since, now = "2026-01-01T00:00:00+00:00", "2026-01-01T00:05:00+00:00"
    one = Phone("a1b2c3d4", "Android · Chrome", since, since, "a1b2c3d4e5")
    two = Phone("f6e5d4c3", "iPhone · Safari", since, since, "f6e5d4c3b2")
    paired = State().put(PairingState(phones=(one, two)))
    seen = Phone("f6e5d4c3", "iPhone · Safari", since, now, "f6e5d4c3b2")
    assert phone_seen(paired, PhoneSeen("f6e5d4c3", now)) == Outcome(
        State().put(PairingState(phones=(one, seen))),
        effects=(SavePhones((one, seen)),),
    )


def test_a_phone_that_is_not_paired_is_not_added_and_no_phone_changes() -> None:
    since, now = "2026-01-01T00:00:00+00:00", "2026-01-01T00:05:00+00:00"
    one = Phone("a1b2c3d4", "Android · Chrome", since, since, "a1b2c3d4e5")
    paired = State().put(PairingState(phones=(one,)))
    assert phone_seen(paired, PhoneSeen("f6e5d4c3", now)) == Outcome(
        paired, effects=(SavePhones((one,)),)
    )
