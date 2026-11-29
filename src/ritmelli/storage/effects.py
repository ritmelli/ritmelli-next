from dataclasses import dataclass

from ritmelli.kernel import Effect


@dataclass(frozen=True)
class SaveSettings(Effect):
    name: str
    value: float
