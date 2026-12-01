from ritmelli.features.window.on_window_raised import window_raised
from ritmelli.kernel import Outcome, State
from ritmelli.ports.window.effects import RaiseWindow, WindowRaised


def test_the_window_that_came_to_the_front_answers_and_changes_nothing() -> None:
    assert window_raised(State(), WindowRaised(RaiseWindow())) == Outcome(State())
