import asyncio
import threading
from dataclasses import dataclass
from functools import partial

import pytest

from ritmelli.kernel import Command, Outcome, Role, State, command
from ritmelli.kernel.command import Registry
from ritmelli.kernel.command_test import Done
from ritmelli.kernel.keeper import Keeper, Reply
from ritmelli.kernel.keeper_test import Count, kept, started
from ritmelli.kernel.reply_test import LOOK, Heard, held


@command(roles={Role.PHONE, Role.REMOTE}, example={})
@dataclass(frozen=True)
class Bump(Command):
    def apply(self, state: State, /) -> Outcome[Done]:
        n = state[Count].n + 1
        return Outcome(state.put(Count(n)), result=Done(n))


def bumps(request: pytest.FixtureRequest) -> Keeper:
    return started(request, Keeper(Registry({"bump": Bump}, (), {}), {}, State()))


def test_a_remote_request_sent_again_applies_once_and_gets_the_same_reply(
    request: pytest.FixtureRequest,
) -> None:
    keeper = bumps(request)
    asked = [
        keeper.submit("bump", {}, Role.REMOTE, "a"),
        keeper.submit("bump", {}, Role.REMOTE, "a"),
        keeper.submit("bump", {}, Role.PHONE, "a"),
        keeper.submit("bump", {}, Role.REMOTE, ""),
        keeper.submit("bump", {}, Role.REMOTE, ""),
    ]
    assert [each.result(1) for each in asked] == [
        Reply(1, Done(1), None),
        Reply(1, Done(1), None),
        Reply(2, Done(2), None),
        Reply(3, Done(3), None),
        Reply(4, Done(4), None),
    ]


def test_the_keeper_keeps_the_replies_of_the_last_64_remote_requests(
    request: pytest.FixtureRequest,
) -> None:
    keeper = bumps(request)
    for n in range(65):
        keeper.submit("bump", {}, Role.REMOTE, str(n))
    again = [keeper.submit("bump", {}, Role.REMOTE, n).result(1) for n in ("1", "0")]
    assert again == [Reply(2, Done(2), None), Reply(66, Done(66), None)]


def test_a_call_that_drops_while_its_request_runs_leaves_the_other_call_its_reply(
    request: pytest.FixtureRequest,
) -> None:
    release = threading.Event()
    keeper = started(request, kept(LOOK, "general", partial(held, release)))

    async def both() -> Reply:
        asked = [keeper.submit("look", {"ref": "x"}, Role.REMOTE, "a") for _ in "ab"]
        first, second = map(asyncio.wrap_future, asked)
        first.cancel()
        release.set()
        return await second

    assert asyncio.run(both()) == Reply(0, Heard("stream:x"), None)
