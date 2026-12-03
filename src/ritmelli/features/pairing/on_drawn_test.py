from ritmelli.features.pairing.on_drawn import Paired, drawn
from ritmelli.features.pairing.ops.shown import shown
from ritmelli.features.pairing.state import PairingState, Phone
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.ports.secret.effects import Draw, Drawn
from ritmelli.storage.effects import SavePhones

KEY_HASH = "0e8e958f80db381f5f07b41c1eff87c548bbc36c39d22d67bc582c183e7a29b3"


def test_a_drawn_key_adds_a_phone_by_its_sha256_saves_the_list_and_replies() -> None:
    at = "2026-01-01T00:00:00+00:00"
    first = Phone("a1b2c3d4", "iPhone · Safari", at, at, "a1b2c3d4")
    event = Drawn(Draw("key", "Android · Chrome"), "mock-key-1", at)
    added = Phone("0e8e958f", "Android · Chrome", at, at, KEY_HASH)
    assert drawn(State().put(PairingState((first,))), event) == Outcome(
        State().put(PairingState((first, added))),
        effects=(SavePhones((first, added)),),
        result=Paired("0e8e958f", "mock-key-1"),
    )


def test_a_drawn_code_ends_the_burn_and_the_misses_and_runs_out_in_300_s() -> None:
    url, at = "http://192.0.2.1:8799/t/ritmelli/", "2026-01-01T00:00:00+00:00"
    burned = State().put(PairingState(burned=True, home_url=url, misses=5))
    event = Drawn(Draw("code", "", lane="pairing.draw"), "482913", at)
    fresh = PairingState(code="482913", home_url=url)
    assert drawn(burned, event) == Outcome(
        State().put(fresh),
        effects=(Wait(300.0, lane="pairing.code"),),
        result=shown(fresh),
    )
