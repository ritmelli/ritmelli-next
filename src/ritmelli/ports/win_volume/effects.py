from dataclasses import dataclass

from ritmelli.kernel import Effect, Event


@dataclass(frozen=True)
class SetMicVolume(Effect):
    level: float


@dataclass(frozen=True)
class MicVolumeRead(Event, feature="voice"):
    level: float
