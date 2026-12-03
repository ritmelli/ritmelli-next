from dataclasses import dataclass

from ritmelli.kernel import Constant, Event, Role, shown, slice_

FIRST_VOLUME = Constant(0.6, "level", why="The volume of a new install, as in v0.7.0.")


@dataclass(frozen=True)
class Duck:
    db: float
    ms: int


@slice_
@dataclass(frozen=True)
class MixState:
    volume: float = shown(FIRST_VOLUME, to={Role.PHONE, Role.REMOTE})
    monitor_volume: float = shown(0.6, to={Role.PHONE})
    monitor: bool = shown(True, to={Role.PHONE})
    auto_level: bool = shown(True, to={Role.PHONE})
    ducked: Duck | None = shown(None, to={Role.PHONE})


@dataclass(frozen=True)
class SoundStarted(Event, feature="mix"): ...
