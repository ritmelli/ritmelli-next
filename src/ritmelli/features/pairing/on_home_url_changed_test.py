from ritmelli.features.pairing.on_home_url_changed import home_url_changed
from ritmelli.features.pairing.state import HomeUrlChanged, PairingState
from ritmelli.kernel import Outcome, State


def test_the_home_address_takes_the_new_one_and_the_code_stays() -> None:
    url = "http://192.0.2.1:8799/t/ritmelli/"
    showing = State().put(PairingState(code="123456"))
    assert home_url_changed(showing, HomeUrlChanged(url)) == Outcome(
        State().put(PairingState(code="123456", home_url=url))
    )
