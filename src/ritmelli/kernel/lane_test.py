from dataclasses import dataclass
from queue import SimpleQueue

import pytest

from ritmelli.kernel import Command, Event, Outcome, Role, State, command
from ritmelli.kernel.command import Registry
from ritmelli.kernel.command_test import Done
from ritmelli.kernel.keeper import Reply
from ritmelli.kernel.keeper_test import Count, Resolve, kept, started
from ritmelli.kernel.message import message


@dataclass(frozen=True)
class Resolved(Event):
    of: Resolve


@command(roles={Role.PC}, example={"ref": "x"})
@dataclass(frozen=True)
class Load(Command):
    ref: str

    def apply(self, state: State, /) -> Outcome[Done]:
        return Outcome(state, reply_on=Resolve(self.ref, lane="deck.load"))


def loaded(state: State, _event: Resolved, /) -> Outcome[Done]:
    n = state[Count].n + 1
    return Outcome(state.put(Count(n)), result=Done(n))


def test_a_newer_effect_of_a_lane_supersedes_the_older_reply_and_drops_its_event(
    request: pytest.FixtureRequest,
) -> None:
    sent: SimpleQueue[Resolve] = SimpleQueue()
    registry = Registry({"load": Load}, (), {("lane_test", Resolved): loaded})
    keeper = started(request, kept(registry, "sound", lambda each, _: sent.put(each)))
    first = keeper.submit("load", {"ref": "x"}, Role.PC, "")
    second = keeper.submit("load", {"ref": "x"}, Role.PC, "")
    older, newer = sent.get(timeout=1), sent.get(timeout=1)
    superseded = message("ritmelli.kernel", "kernel.superseded")
    assert (older == newer, first.result(1)) == (True, Reply(0, None, superseded))
    keeper.post(Resolved(older))
    keeper.post(Resolved(newer))
    assert second.result(1) == Reply(1, Done(1), None)
