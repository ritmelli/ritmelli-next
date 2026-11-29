from dataclasses import dataclass
from functools import partial
from queue import SimpleQueue

import pytest

from ritmelli.kernel import Command, Emit, Event, Outcome, Role, State, command
from ritmelli.kernel.command import Registry
from ritmelli.kernel.command_test import Done
from ritmelli.kernel.keeper import Reply, Snapshot
from ritmelli.kernel.keeper_test import Heard, Resolve, kept, started
from ritmelli.kernel.reaction import Reactions


@dataclass(frozen=True)
class Resolved(Event):
    of: Resolve


@dataclass(frozen=True)
class Ticked(Event, feature="autoplay"):
    pass


@dataclass(frozen=True)
class Bumped(Event, feature="b"):
    pass


@command(roles={Role.PC}, example={"ref": "x"})
@dataclass(frozen=True)
class Find(Command):
    ref: str

    def apply(self, state: State, /) -> Outcome[Done]:
        return Outcome(state, reply_on=Resolve(self.ref))


def hear(name: str, state: State, _event: Event, /) -> Outcome[Done]:
    return Outcome(state.put(Heard((*state[Heard].names, name))))


def tick(state: State, _event: Ticked, /) -> Outcome[Done]:
    ticked = state.put(Heard(("ticked",)))
    return Outcome(ticked, effects=(Resolve("x"),), events=(Bumped(),))


def answer(effect: Resolve, emit: Emit, /) -> None:
    emit(Resolved(effect))


def test_each_event_reaches_its_emitter_or_its_feature_in_order_and_a_reply_on_waits(
    request: pytest.FixtureRequest,
) -> None:
    reactions: Reactions = {
        ("route_test", Resolved): partial(hear, "route_test"),
        ("autoplay", Resolved): partial(hear, "autoplay"),
        ("autoplay", Ticked): tick,
        ("b", Bumped): partial(hear, "b"),
    }
    keeper = kept(Registry({"find": Find}, (), reactions), "sound", answer)
    seen: SimpleQueue[Snapshot] = SimpleQueue()
    keeper.subscribe(seen.put)
    reply = keeper.submit("find", {"ref": "x"}, Role.PC, "")
    keeper.post(Ticked())
    started(request, keeper)
    got = [seen.get(timeout=1) for _ in range(4)]
    keeper.stop()
    assert [(now.rev, now.state[Heard].names) for now in got] == [
        (1, ("ticked",)),
        (2, ("ticked", "route_test")),
        (3, ("ticked", "route_test", "autoplay")),
        (4, ("ticked", "route_test", "autoplay", "b")),
    ]
    assert (seen.empty(), reply.result(1)) == (True, Reply(2, None, None))
