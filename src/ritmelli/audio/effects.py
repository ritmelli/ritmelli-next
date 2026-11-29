from dataclasses import dataclass

from ritmelli.kernel import Effect


@dataclass(frozen=True)
class SetMusicGain(Effect):
    level: float
