WRITTEN_AT = 48000


def pitch(
    rate: float, semitones: float, window: float, crossfade: float, /
) -> list[float]:
    scale = rate / WRITTEN_AT
    return [1 - 2 ** (semitones / 12), window * scale, crossfade * scale]
