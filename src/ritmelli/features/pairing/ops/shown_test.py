import hashlib

from ritmelli.features.pairing.ops.shown import Pairing, shown
from ritmelli.features.pairing.state import PairingState

URL = "http://192.0.2.1:8799/t/ritmelli/"
ROWS_OF_V0_7_0 = "f647cbfe2e5b3bd1a639260447a5db1f429ca8da89af089968d0a275ef8d7788"


def test_the_qr_code_opens_the_page_with_the_code_as_v0_7_0_draws_it() -> None:
    pairing = shown(PairingState(code="123456", home_url=URL))
    rows = "\n".join(pairing.qr).encode()
    assert (pairing.url, pairing.code, pairing.burned) == (URL, "123456", False)
    assert hashlib.sha256(rows).hexdigest() == ROWS_OF_V0_7_0


def test_with_no_home_address_neither_the_code_nor_the_burn_shows() -> None:
    hidden = [shown(PairingState(code="123456")), shown(PairingState(burned=True))]
    assert hidden == 2 * [Pairing(None, None, False, ())]


def test_a_burned_code_shows_the_address_and_the_burn_with_no_qr_code() -> None:
    burned = PairingState(burned=True, home_url=URL, misses=5)
    assert shown(burned) == Pairing(URL, None, True, ())
