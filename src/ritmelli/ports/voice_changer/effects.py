from dataclasses import dataclass
from typing import Literal

from ritmelli.kernel import Effect, Event

ChildReason = Literal["filter", "voice", "engine", "card", "convert"]


@dataclass(frozen=True)
class StartVoiceChanger(Effect):
    voice: str
    speaker_hz: float | None


@dataclass(frozen=True)
class StopVoiceChanger(Effect):
    pass


@dataclass(frozen=True)
class VoiceChangerListening(Event, feature="voice"):
    of: StartVoiceChanger
    progress: float


@dataclass(frozen=True)
class VoiceChangerMeasured(Event, feature="voice"):
    of: StartVoiceChanger
    hz: float


@dataclass(frozen=True)
class VoiceChangerFailed(Event, feature="voice"):
    of: StartVoiceChanger
    reason: ChildReason | Literal["ended"]
