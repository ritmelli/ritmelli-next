import math
import struct
from collections.abc import Callable
from functools import partial

from ritmelli.features.voice.ops.effect import Stage, VoiceEffectDefinition

HEADER = struct.Struct("<IIddIIII5d")
MAGIC = 0x315A5652
VERSION = 1
LEVELED = 1
NO_EXTRA = 0
NO_GENERATOR = 0
LEVELER = (10 ** (-50 / 10), 0.99, 0.08, 10 ** (20 / 20), 0.23)
HIGHEST_CUT = 0.49
MOST_STAGES = 32


class DoesNotFit(ValueError): ...


def preset(effect: VoiceEffectDefinition, rate: float, /) -> bytes:
    rows = [row for stage in effect.stages for row in _rows(effect.id, stage, rate)]
    if len(rows) > MOST_STAGES:
        raise DoesNotFit(f"{effect.id}: {len(rows)} stages, over {MOST_STAGES}")
    gain = 10 ** (effect.compensation_db / 20)
    head = HEADER.pack(
        MAGIC, VERSION, rate, gain, LEVELED, len(rows), NO_EXTRA, NO_GENERATOR, *LEVELER
    )
    body = [struct.pack(f"<II{len(n)}d", code, len(n), *n) for code, n in rows]
    return head + b"".join(body)


def _rows(name: str, stage: Stage, rate: float) -> list[tuple[int, list[float]]]:
    if stage.kind not in STAGES:
        raise ValueError(f"{name}: no stage {stage.kind}, only {', '.join(STAGES)}.")
    code, names, write = STAGES[stage.kind]
    if sorted(stage.numbers) != sorted(names):
        raise ValueError(f"{name}: a {stage.kind} stage takes {', '.join(names)}.")
    try:
        numbers = write(rate, *(_float32(stage.numbers[each]) for each in names))
    except ArithmeticError as error:
        given = dict(stage.numbers)
        raise ValueError(
            f"{name}: a {stage.kind} stage with {given} fails: {error}"
        ) from error
    return [(code, numbers)] if numbers else []


def _float32(number: float) -> float:
    return struct.unpack("<f", struct.pack("<f", number))[0]


def _filter_db(db: float) -> float:
    gain = _float32(10 ** _float32(db * _float32(0.05)))
    return _float32(_float32(math.log10(gain)) * 20)


def _section(rate: float, hz: float, *six: float) -> list[float]:
    if hz >= HIGHEST_CUT * rate:
        return []
    return [1.0, *(each / six[3] for each in six[:3] + six[4:])]


def _peak(rate: float, hz: float, gain_db: float, q: float) -> list[float]:
    a, w = 10 ** (_filter_db(gain_db) / 40), 2 * math.pi * hz / rate
    al, c = math.sin(w) / (2 * q), math.cos(w)
    return _section(
        rate, hz, 1 + al * a, -2 * c, 1 - al * a, 1 + al / a, -2 * c, 1 - al / a
    )


def _shelf(side: int, rate: float, hz: float, gain_db: float, q: float) -> list[float]:
    a, w = 10 ** (_filter_db(gain_db) / 40), 2 * math.pi * hz / rate
    be, c = math.sin(w) * math.sqrt(a) / q, side * math.cos(w)
    k, m = (a + 1) - (a - 1) * c, (a + 1) + (a - 1) * c
    b1, a1 = side * 2 * a * ((a - 1) - (a + 1) * c), side * -2 * ((a - 1) + (a + 1) * c)
    return _section(rate, hz, a * (k + be), b1, a * (k - be), m + be, a1, m - be)


def _lowpass(rate: float, hz: float) -> list[float]:
    n = math.tan(math.pi * hz / rate)
    return _section(
        rate, hz, n / (n + 1), n / (n + 1), 0.0, 1.0, (n - 1) / (n + 1), 0.0
    )


def _gain(_rate: float, db: float) -> list[float]:
    return [10 ** (db / 20)]


def _kept(_rate: float, *numbers: float) -> list[float]:
    return list(numbers)


STAGES: dict[str, tuple[int, tuple[str, ...], Callable[..., list[float]]]] = {
    "peak": (1, ("hz", "gain_db", "q"), _peak),
    "low_shelf": (1, ("hz", "gain_db", "q"), partial(_shelf, 1)),
    "high_shelf": (1, ("hz", "gain_db", "q"), partial(_shelf, -1)),
    "lowpass": (1, ("hz",), _lowpass),
    "gain": (3, ("db",), _gain),
    "compressor": (10, ("threshold_db", "ratio", "attack_ms", "release_ms"), _kept),
    "limiter": (11, ("threshold_db", "release_ms"), _kept),
    "distortion": (12, ("drive_db",), _kept),
    "bitcrush": (13, ("bits",), _kept),
    "delay": (14, ("seconds", "feedback", "mix"), _kept),
    "chorus": (15, ("rate_hz", "depth", "delay_ms", "feedback", "mix"), _kept),
    "phaser": (16, ("rate_hz", "depth", "hz", "feedback", "mix"), _kept),
}
