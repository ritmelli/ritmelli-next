from ritmelli.features.library.on_covers_due import covers_due
from ritmelli.features.library.state import CoversDue
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait


def test_the_covers_start_after_one_step_on_their_lane() -> None:
    assert covers_due(State(), CoversDue()) == Outcome(
        State(), effects=(Wait(2.0, lane="library.covers"),)
    )
