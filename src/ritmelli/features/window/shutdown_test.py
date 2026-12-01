from ritmelli.features.window.shutdown import Shutdown
from ritmelli.features.window.state import WindowState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.window.effects import CloseWindow
from ritmelli.testing import run


def test_the_shutdown_marks_the_app_closing_and_closes_the_window() -> None:
    assert run(WindowState(welcome_seen=True), Shutdown()) == Outcome(
        State().put(WindowState(welcome_seen=True, closing=True)),
        effects=(CloseWindow(),),
    )
