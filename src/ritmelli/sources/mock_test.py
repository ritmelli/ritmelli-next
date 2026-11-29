from ritmelli.kernel import Event
from ritmelli.sources.effects import Resolve, Resolved, ResolveFailed
from ritmelli.sources.mock import resolve


def test_the_mock_resolves_a_track_to_memory_and_refuses_mock_refuse() -> None:
    one, refuse = Resolve("mock:one"), Resolve("mock:refuse")
    events: list[Event] = []
    resolve(one, events.append)
    resolve(refuse, events.append)
    assert events == [
        Resolved(one, "memory:mock:one"),
        ResolveFailed(refuse, "mock refused"),
    ]
