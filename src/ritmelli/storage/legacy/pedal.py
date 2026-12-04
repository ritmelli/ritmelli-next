from ritmelli.kernel.codec import Json

NAME = "pedal_voz.json"


def values(data: Json, /) -> dict[str, float | str]:
    if not isinstance(data, dict):
        return {}
    found: dict[str, float | str] = {}
    if isinstance(voice := data.get("voz"), str):
        found["voice.pedal_voice"] = voice
    if isinstance(speaker_hz := data.get("falante_hz"), float):
        found["voice.speaker_hz"] = speaker_hz
    return found
