from ritmelli.features.window.dismiss_welcome import DismissWelcome
from ritmelli.features.window.state import WindowState
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import SaveSettings
from ritmelli.testing import run


def test_dismissed_the_welcome_is_seen_and_saved_as_window_welcome_seen() -> None:
    assert run(WindowState(), DismissWelcome()) == Outcome(
        State().put(WindowState(welcome_seen=True)),
        effects=(SaveSettings("window.welcome_seen", True),),
    )
