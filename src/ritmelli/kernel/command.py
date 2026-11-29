"""How a feature is written. The kernel finds each part by its folder and file name.

features/<subject>/<command>.py holds one command, named for the file:

    @command(roles={Role.PC, Role.PHONE}, example={"step": "down"})
    @dataclass(frozen=True)
    class Volume(Command):
        step: Literal["up", "down"]

        def apply(self, state: State, /) -> Outcome[VolumeSet]: ...

A shell is the same class with example=None and no apply.
features/<subject>/on_<event>.py holds the reaction to that event (on_resolved.py):

    @on(Resolved)
    def resolved(state: State, event: Resolved, /) -> Outcome[NowPlaying]: ...

features/<subject>/ops/<operation>.py holds one public operation, named for the file.
features/<subject>/state.py holds the slice, a @slice_ over @dataclass(frozen=True), and
the domain events that belong to the feature.

Who reacts to an event:
1. An event that results from an effect carries the effect in `of`. It goes back only to
   the feature whose apply or reaction returned that effect.
2. Any other event belongs to one feature: class TrackEnded(Event, feature="queue").
   The start refuses a reaction to it in another feature.
3. A rule that two commands use lives in ops/.

When another feature must act on such an event, the feature it belongs to reacts and
returns a domain event of the other one: Outcome(state, events=(QueueEmptied(),)), with
class QueueEmptied(Event, feature="autoplay") in features/autoplay/state.py.
The domain event is handled after the new state is published.

Names: a command is named for its file, an event is a past participle (TrackEnded), an
effect is an imperative (SaveSettings), and a slice is <Subject>State.
"""

import importlib
import pkgutil
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from inspect import getmembers, isclass
from types import ModuleType
from typing import Any, ClassVar, NamedTuple, get_type_hints

from ritmelli.kernel.constant import Constant
from ritmelli.kernel.effect import Effect, Event
from ritmelli.kernel.message import Message
from ritmelli.kernel.reaction import Reactions, reactions
from ritmelli.kernel.roles import Role
from ritmelli.kernel.state import SLICES, State


@dataclass(frozen=True)
class Command:
    TIMEOUT: ClassVar[Constant] = Constant(
        10.0, "s", why="A caller waits this long for a reply that needs an effect."
    )
    ROLES: ClassVar[frozenset[Role]]
    EXAMPLE: ClassVar[Mapping[str, object] | None]


@dataclass(frozen=True)
class Result: ...


@dataclass(frozen=True)
class Rejected:
    key: str
    params: Mapping[str, str | Message]

    def __init__(self, key: str, /, **params: str | Message) -> None:
        object.__setattr__(self, "key", key)
        object.__setattr__(self, "params", params)


@dataclass(frozen=True)
class Outcome[R: Result]:
    state: State
    effects: tuple[Effect, ...] = ()
    events: tuple[Event, ...] = ()
    result: R | None = None
    rejected: Rejected | None = None
    reply_on: Effect | None = None


class Registry(NamedTuple):
    commands: Mapping[str, type[Command]]
    slices: tuple[type[object], ...]
    reactions: Mapping[tuple[str, type[Event]], Callable[[State, Any], Outcome[Any]]]


def _file(module: str) -> str:
    return "/".join(module.split(".")[1:]) + ".py"


def command[C: type[Command]](
    *, roles: set[Role], example: Mapping[str, object] | None
) -> Callable[[C], C]:
    def declare(cls: C) -> C:
        where = f"{_file(cls.__module__)}: {cls.__name__}"
        if "__dataclass_params__" not in vars(cls):
            raise TypeError(
                f"{where} is not a frozen dataclass."
                " Write @dataclass(frozen=True) right under @command."
            )
        cls.ROLES = frozenset(roles)
        cls.EXAMPLE = example
        hints = get_type_hints(cls)
        for name, value in vars(cls).items():
            data = not (callable(value) or hasattr(value, "__get__"))
            if data and not (name in hints or name.startswith("_")):
                raise TypeError(
                    f"{where}.{name} has no type annotation."
                    " The contract is built from the annotations. Write the type."
                )
        if example is None and hasattr(cls, "apply"):
            raise TypeError(f"{where} has an apply: write its example in @command.")
        return cls

    return declare


def discover(package: ModuleType, /) -> Registry:
    from ritmelli.kernel.codec import refuse_unknown

    commands: dict[str, type[Command]] = {}
    slices: list[type[object]] = []
    reacting: Reactions = {}
    for found in pkgutil.walk_packages(package.__path__, f"{package.__name__}."):
        name, where = found.name, _file(found.name)
        if found.ispkg or name.endswith(("_test", "_measure")):
            continue
        module = importlib.import_module(name)
        mine = [k for _, k in getmembers(module, isclass) if k.__module__ == name]
        declared = [k for k in mine if issubclass(k, Command)]
        shaped = [k for k in mine if k in SLICES]
        stem = name.rsplit(".", 1)[-1]
        named = stem == "tuning" or ".ops." in name
        reacts = reactions(name, where)
        if not (declared or shaped or reacts or named):
            raise TypeError(
                f"{where} declares no command, reaction, state or ops. A feature folder"
                " holds commands, their <command>_test.py, on_<event> files, state.py,"
                " ops/, tuning.py and messages.toml. If the rules no longer fit, this is"
                " two features."
            )
        slices += shaped
        reacting |= reacts
        for kind in [*declared, *shaped]:
            refuse_unknown(kind, where)
        title = "".join(map(str.capitalize, stem.split("_")))
        for kind in declared:
            if "ROLES" not in vars(kind):
                raise TypeError(f"{where}: {kind.__name__} needs @command over it.")
            if kind.__name__ != title:
                raise TypeError(
                    f"{where}: {kind.__name__} is not {title}."
                    f" Rename it to {title}, or move it to a file named for it."
                )
            if stem in commands:
                raise TypeError(
                    f"{where}: command '{stem}' is also declared in"
                    f" {_file(commands[stem].__module__)}. One name, one file."
                    " Rename one of them."
                )
            commands[stem] = kind
    return Registry(commands, tuple(slices), reacting)
