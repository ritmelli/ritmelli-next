from ritmelli.kernel import Outcome, Rejected, Result, State, on
from ritmelli.ports.window.effects import WindowMissing


@on(WindowMissing)
def window_missing(state: State, _event: WindowMissing, /) -> Outcome[Result]:
    return Outcome(state, rejected=Rejected("window.missing"))
