from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.window.effects import WindowRaised


@on(WindowRaised)
def window_raised(state: State, _event: WindowRaised, /) -> Outcome[Result]:
    return Outcome(state)
