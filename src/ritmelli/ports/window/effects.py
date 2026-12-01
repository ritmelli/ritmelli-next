from dataclasses import dataclass

from ritmelli.kernel import Effect, Event


@dataclass(frozen=True)
class RaiseWindow(Effect):
    pass


@dataclass(frozen=True)
class WindowRaised(Event):
    of: RaiseWindow


@dataclass(frozen=True)
class WindowMissing(Event):
    of: RaiseWindow
    reason: str


@dataclass(frozen=True)
class CloseWindow(Effect):
    pass
