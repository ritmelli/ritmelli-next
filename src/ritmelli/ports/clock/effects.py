from dataclasses import dataclass

from ritmelli.kernel import Effect, Event


@dataclass(frozen=True)
class Wait(Effect):
    seconds: float


@dataclass(frozen=True)
class Waited(Event):
    of: Wait
    at: str
