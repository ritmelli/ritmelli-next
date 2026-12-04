from ritmelli.features.voice.ops.effects import effects
from ritmelli.features.voice.ops.latency import latency_ms
from ritmelli.features.voice.state import VoiceEffectOption


def options() -> tuple[VoiceEffectOption, ...]:
    return tuple(
        VoiceEffectOption(
            each.id, each.name_en, each.group, each.look, latency_ms(each.stages)
        )
        for each in effects()
    )
