import re
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from ritmelli.kernel.effect import Event
from ritmelli.kernel.state import State

if TYPE_CHECKING:
    from ritmelli.kernel.command import Outcome

type Reactions = dict[tuple[str, type[Event]], Callable[..., Any]]
_marked: list[tuple[type[Event], Callable[..., Any]]] = []


def on[E: Event, R: Outcome[Any]](
    event: type[E], /
) -> Callable[[Callable[[State, E], R]], Callable[[State, E], R]]:
    def mark(react: Callable[[State, E], R]) -> Callable[[State, E], R]:
        _marked.append((event, react))
        return react

    return mark


def reactions(name: str, where: str, /) -> Reactions:
    stem, feature = name.rpartition(".")[2], name.split(".")[2]
    found: Reactions = {}
    for e, react in _marked:
        mine = react.__module__ == name
        if mine and found.setdefault((feature, e), react) is not react:
            raise TypeError(f"{where} has two reactions to {e.__name__}. Keep one.")
    for _, event in found:
        file = "on_" + re.sub(r"(?<!^)(?=[A-Z])", "_", event.__name__).lower()
        if file != stem:
            fix = "Name the file" if stem.startswith("on_") else "Move it to"
            raise TypeError(f"{where} reacts to {event.__name__}. {fix} {file}.py.")
        if event.feature is None and "of" not in event.__dataclass_fields__:
            raise TypeError(
                f"{where}: {event.__name__} has no `of` and no feature."
                f' Write class {event.__name__}(Event, feature="<feature>").'
            )
        if event.feature not in (None, feature):
            raise TypeError(
                f"{where}: {event.__name__} belongs to features/{event.feature}."
                " One event, one feature. React to the event that feature emits."
            )
    return found
