from dataclasses import replace

import pytest

from ritmelli.features.pairing.on_waited import waited
from ritmelli.features.pairing.state import PairingState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait, Waited

URL = "http://192.0.2.1:8799/t/ritmelli/"


@pytest.mark.parametrize(
    "start",
    [
        PairingState(code="123456", home_url=URL, misses=2),
        PairingState(burned=True, home_url=URL, misses=5),
    ],
)
def test_the_code_runs_out_and_the_misses_the_burn_and_the_address_stay(
    start: PairingState,
) -> None:
    ended = Waited(Wait(300.0, lane="pairing.code"), "2026-01-01T00:05:00+00:00")
    assert waited(State().put(start), ended) == Outcome(
        State().put(replace(start, code=None))
    )
