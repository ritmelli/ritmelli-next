from ritmelli.kernel import Event
from ritmelli.ports.window.effects import CloseWindow, RaiseWindow, WindowRaised
from ritmelli.ports.window.mock import close_window, closes, raise_window


def test_the_mock_raises_the_window_and_keeps_each_close() -> None:
    raised, closing = RaiseWindow(), CloseWindow()
    events: list[Event] = []
    raise_window(raised, events.append)
    close_window(closing, events.append)
    assert events == [WindowRaised(raised)]
    assert closes[-1] is closing
