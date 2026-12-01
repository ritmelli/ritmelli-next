from dataclasses import dataclass

from ritmelli.kernel import Effect, Event


@dataclass(frozen=True)
class Draw(Effect):
    kind: str
    tag: str


@dataclass(frozen=True)
class Drawn(Event):
    of: Draw
    value: str
    at: str
