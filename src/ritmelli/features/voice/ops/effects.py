from functools import cache
from importlib.resources import files

from ritmelli.features.voice.ops.effect import VoiceEffectDefinition, effect


@cache
def effects() -> tuple[VoiceEffectDefinition, ...]:
    folder = files("ritmelli.features.voice") / "effects"
    tomls = [each for each in folder.iterdir() if each.name.endswith(".toml")]
    read = [
        effect(each.read_bytes().decode(), each.name.removesuffix(".toml"))
        for each in tomls
    ]
    return tuple(sorted(read, key=lambda each: each.order))
