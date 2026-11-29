import importlib
import pkgutil
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from types import ModuleType
from typing import Any, ClassVar, NamedTuple

THREADS = {"storage": 1, "sources": 2, "devices": 1, "general": 1}
RAILS = (*THREADS, "sound")
EFFECT_PACKAGES = (
    "ritmelli.audio",
    "ritmelli.storage",
    "ritmelli.sources",
    "ritmelli.ports",
)


@dataclass(frozen=True)
class Effect:
    lane: str | None = field(default=None, kw_only=True)


@dataclass(frozen=True)
class Event:
    feature: ClassVar[str | None] = None

    def __init_subclass__(cls, *, feature: str | None = None) -> None:
        if feature is not None:
            cls.feature = feature


Emit = Callable[[Event], None]


class Executor(NamedTuple):
    effect: type[Effect]
    rail: str
    run: Callable[[Any, Emit], None]


_marked: list[Executor] = []


def runs[E: Effect](
    effect: type[E], /, *, rail: str
) -> Callable[[Callable[[E, Emit], None]], Callable[[E, Emit], None]]:
    if rail not in RAILS:
        raise ValueError(
            f"@runs({effect.__name__}, rail={rail!r}): no such rail."
            f" Use one of {', '.join(RAILS)}."
        )

    def mark(run: Callable[[E, Emit], None]) -> Callable[[E, Emit], None]:
        _marked.append(Executor(effect, rail, run))
        return run

    return mark


def _imported(packages: tuple[str, ...], name: str) -> Iterator[ModuleType]:
    for package in packages:
        path = importlib.import_module(package).__path__
        for each in pkgutil.walk_packages(path, f"{package}."):
            if each.name.rpartition(".")[2] == name:
                yield importlib.import_module(each.name)


def executors(mode: str, packages: tuple[str, ...], /) -> dict[type[Effect], Executor]:
    found: dict[type[Effect], Executor] = {}
    for module in _imported(packages, mode):
        for each in _marked:
            here = each.run.__module__ == module.__name__
            if here and found.setdefault(each.effect, each) is not each:
                first = found[each.effect].run.__module__
                raise ValueError(
                    f"{each.effect.__module__}.{each.effect.__name__} has two executors"
                    f" in --{mode}: in {first} and in {module.__name__}. Keep one."
                )
    for module in _imported(packages, "effects"):
        for each in vars(module).values():
            defined = isinstance(each, type) and each.__module__ == module.__name__
            if defined and issubclass(each, Effect) and each not in found:
                raise ValueError(
                    f"{module.__name__}.{each.__name__} has no executor in --{mode}."
                    f" Add @runs({each.__name__}, rail=...) in a {mode}.py next to it."
                )
    return found
