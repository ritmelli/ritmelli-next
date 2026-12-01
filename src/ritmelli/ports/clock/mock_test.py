from ritmelli.kernel import Event
from ritmelli.ports.clock.effects import Wait
from ritmelli.ports.clock.mock import wait, waits


def test_the_mock_keeps_each_wait_and_never_fires_it() -> None:
    events: list[Event] = []
    wait(Wait(300.0), events.append)
    assert (waits[-1:], events) == ([Wait(300.0)], [])
