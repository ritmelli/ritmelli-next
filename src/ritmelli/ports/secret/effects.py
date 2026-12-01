from dataclasses import dataclass
from typing import Literal

from ritmelli.kernel import Effect, Event


@dataclass(frozen=True)
class Draw(Effect):
    kind: Literal["code", "key"]
    tag: str


@dataclass(frozen=True)
class Drawn(Event):
    of: Draw
    value: str
    at: str
