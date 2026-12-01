from dataclasses import dataclass

from ritmelli.kernel import Role, shown, slice_


@dataclass(frozen=True)
class VoiceEffectOption:
    id: str
    name: str
    group: str


@dataclass(frozen=True)
class Pedal:
    voice: str
    progress: float | None


@slice_
@dataclass(frozen=True)
class VoiceState:
    mic_volume: float = shown(1.0, to={Role.PHONE})
    muted: bool = shown(False, to={Role.PHONE})
    monitor: bool = shown(False, to={Role.PHONE})
    monitor_volume: float = shown(0.8, to={Role.PHONE})
    effect: str = shown("none", to={Role.PHONE})
    effects: tuple[VoiceEffectOption, ...] = shown((), to={Role.PHONE})
    pedal: Pedal | None = shown(None, to={Role.PHONE})
    rate: int = 48000
    asked: str | None = None
