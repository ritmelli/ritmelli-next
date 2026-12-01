from ritmelli.features.window.on_window_missing import window_missing
from ritmelli.kernel import Outcome, Rejected, State, message
from ritmelli.ports.window.effects import RaiseWindow, WindowMissing


def test_a_window_that_is_not_there_is_refused_with_its_text() -> None:
    missing = WindowMissing(RaiseWindow(), "no window")
    refused = Rejected("window.missing")
    assert window_missing(State(), missing) == Outcome(State(), rejected=refused)
    assert message(window_missing.__module__, refused.key).text == (
        "Ritmelli has no window open to bring to the front."
    )
