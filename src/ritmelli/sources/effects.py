from dataclasses import dataclass

from ritmelli.kernel import Effect, Event


@dataclass(frozen=True)
class Resolve(Effect):
    ref: str


@dataclass(frozen=True)
class Resolved(Event):
    of: Resolve
    stream: str


@dataclass(frozen=True)
class ResolveFailed(Event):
    of: Resolve
    reason: str
