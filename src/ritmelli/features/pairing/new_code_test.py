from ritmelli.features.pairing.new_code import NewCode
from ritmelli.features.pairing.state import PairingState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.secret.effects import Draw
from ritmelli.testing import run


def test_a_burned_code_gives_way_to_a_draw_in_the_lane_of_the_code_draws() -> None:
    burned = PairingState(burned=True, misses=5)
    assert run(burned, NewCode()) == Outcome(
        State().put(burned), reply_on=Draw("code", "", lane="pairing.draw")
    )
