from ritmelli.features.pairing.ops.shown import Pairing, shown
from ritmelli.features.pairing.show_pairing import ShowPairing
from ritmelli.features.pairing.state import PairingState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.secret.effects import Draw
from ritmelli.testing import run

URL = "http://192.0.2.1:8799/t/ritmelli/"


def test_with_no_home_address_it_shows_no_code_and_draws_none() -> None:
    assert run(PairingState(), ShowPairing("/")) == Outcome(
        State().put(PairingState()), result=Pairing(None, None, False, ())
    )


def test_with_no_code_it_draws_one_in_the_lane_of_the_code_draws() -> None:
    start = PairingState(home_url=URL, misses=2)
    assert run(start, ShowPairing("/")) == Outcome(
        State().put(start), reply_on=Draw("code", "", lane="pairing.draw")
    )


def test_a_code_or_a_burned_one_shows_at_once_and_the_burned_one_stays() -> None:
    showing = PairingState(code="123456", home_url=URL)
    burned = PairingState(burned=True, home_url=URL, misses=5)
    assert [run(each, ShowPairing("/")) for each in (showing, burned)] == [
        Outcome(State().put(each), result=shown(each)) for each in (showing, burned)
    ]
