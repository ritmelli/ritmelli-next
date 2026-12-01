from ritmelli.features.pairing.on_waited import waited
from ritmelli.features.pairing.state import PairingState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait, Waited


def test_the_code_runs_out_and_the_misses_the_burn_and_the_address_stay() -> None:
    url = "http://192.0.2.1:8799/t/ritmelli/"
    showing = State().put(PairingState(code="123456", home_url=url, misses=2))
    ended = Waited(Wait(300.0, lane="pairing.code"), "2026-01-01T00:05:00+00:00")
    assert waited(showing, ended) == Outcome(
        State().put(PairingState(home_url=url, misses=2))
    )
