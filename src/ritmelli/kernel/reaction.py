import re
from collections.abc import Callable
from typing import Any

from ritmelli.kernel.effect import Event
from ritmelli.kernel.state import State

_marked: list[tuple[type[Event], Callable[..., Any]]] = []


def on[E: Event, R](
    event: type[E], /
) -> Callable[[Callable[[State, E], R]], Callable[[State, E], R]]:
    def mark(react: Callable[[State, E], R]) -> Callable[[State, E], R]:
        _marked.append((event, react))
        return react

    return mark


def reactions(
    name: str, where: str, /
) -> dict[tuple[str, type[Event]], Callable[..., Any]]:
    stem, feature = name.rpartition(".")[2], name.split(".")[2]
    found = {(feature, e): react for e, react in _marked if react.__module__ == name}
    if stem.startswith("on_") and not found:
        title = "".join(map(str.capitalize, stem[3:].split("_")))
        raise TypeError(
            f"{where} has no reaction."
            f" Write @on({title}) over the function that handles the event."
        )
    for _, event in found:
        file = "on_" + re.sub(r"(?<!^)(?=[A-Z])", "_", event.__name__).lower()
        if file != stem:
            raise TypeError(
                f"{where} reacts to {event.__name__}. Name the file {file}.py."
            )
        if event.feature not in (None, feature):
            raise TypeError(
                f"{where}: {event.__name__} belongs to features/{event.feature}."
                " One event, one feature. React to the event that feature emits."
            )
    return found
