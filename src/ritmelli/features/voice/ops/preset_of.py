from ritmelli.features.voice.ops.effects import effects
from ritmelli.features.voice.ops.pedal import PEDAL
from ritmelli.features.voice.ops.preset import preset


def preset_of(effect_id: str, rate: int, /) -> bytes:
    if effect_id in ("none", PEDAL):
        return b""
    return preset({each.id: each for each in effects()}[effect_id], rate)
