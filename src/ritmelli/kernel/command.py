import importlib
import pkgutil
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from inspect import getmembers, isclass
from types import ModuleType
from typing import ClassVar, NamedTuple, get_type_hints

from ritmelli.kernel.constant import Constant
from ritmelli.kernel.message import Message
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
    effects: tuple[object, ...] = ()
    result: R | None = None
    rejected: Rejected | None = None


class Registry(NamedTuple):
    commands: Mapping[str, type[Command]]
    slices: tuple[type[object], ...]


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
        if not (declared or shaped or named):
            raise TypeError(
                f"{where} declares no command, reaction, state or ops. A feature folder"
                " holds commands, their <command>_test.py, on_<event> files, state.py,"
                " ops/, tuning.py and messages.toml. If the rules no longer fit, this is"
                " two features."
            )
        slices += shaped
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
    return Registry(commands, tuple(slices))
