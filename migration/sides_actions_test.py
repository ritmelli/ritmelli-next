import new
import old
import pytest
from sides_test import asker

type Call = tuple[str, dict[str, object]]

NEXT: dict[str, object] = {"id": "ends", "next": True}
SENT: dict[str, tuple[dict[str, object], Call, Call]] = {
    "pause": ({}, ("/api/pause", {}), ("/api/command/pause", {})),
    "resume": ({}, ("/api/resume", {}), ("/api/command/resume", {})),
    "toggle": ({}, ("/api/toggle", {}), ("/api/command/toggle", {})),
    "stop": ({}, ("/api/stop", {}), ("/api/command/stop", {})),
    "previous": ({}, ("/api/prev", {}), ("/api/command/previous", {})),
    "enqueue_shelf": (NEXT, ("/api/queue", NEXT), ("/api/command/enqueue", NEXT)),
}


@pytest.mark.parametrize("action", SENT)
def test_each_side_sends_the_route_or_the_command_of_the_action(action: str) -> None:
    args, route, command = SENT[action]
    (olds, old_ask), (news, new_ask) = asker("old"), asker("new")
    old.ACTIONS[action](old_ask, args)
    new.ACTIONS[action](new_ask, args)
    assert (olds, news) == ([route], [command])
