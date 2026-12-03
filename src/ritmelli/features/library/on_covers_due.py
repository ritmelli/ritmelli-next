from ritmelli.features.library.state import CoversDue
from ritmelli.features.library.tuning import COVER_STEP
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait


@on(CoversDue)
def covers_due(state: State, _event: CoversDue, /) -> Outcome[Result]:
    return Outcome(state, effects=(Wait(COVER_STEP, lane="library.covers"),))
