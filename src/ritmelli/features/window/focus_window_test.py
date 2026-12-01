from ritmelli.features.window.focus_window import FocusWindow
from ritmelli.kernel import Outcome, State
from ritmelli.ports.window.effects import RaiseWindow
from ritmelli.testing import run


def test_the_reply_waits_for_the_window_to_come_to_the_front() -> None:
    assert run(State(), FocusWindow()) == Outcome(State(), reply_on=RaiseWindow())
