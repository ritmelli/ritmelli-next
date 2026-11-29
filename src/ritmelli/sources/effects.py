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


@dataclass(frozen=True)
class SearchTracks(Effect):
    text: str
    count: int
    start: int


@dataclass(frozen=True)
class Hit:
    ref: str
    title: str
    duration: float | None
    channel: str | None
    thumb: str | None


@dataclass(frozen=True)
class TracksFound(Event):
    of: SearchTracks
    hits: tuple[Hit, ...]


@dataclass(frozen=True)
class SearchFailed(Event):
    of: SearchTracks
    reason: str
