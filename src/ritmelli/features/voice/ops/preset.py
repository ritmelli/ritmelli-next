import math
import struct
from collections.abc import Callable
from functools import partial

from ritmelli.features.voice.ops.agc import agc
from ritmelli.features.voice.ops.butterworth import butterworth
from ritmelli.features.voice.ops.decimator import decimator
from ritmelli.features.voice.ops.effect import Stage, VoiceEffectDefinition
from ritmelli.features.voice.ops.fdn import NUMBERS as FDN
from ritmelli.features.voice.ops.fdn import fdn
from ritmelli.features.voice.ops.half_band import half_band
from ritmelli.features.voice.ops.multiband import CUTS, multiband
from ritmelli.features.voice.ops.multiband import NUMBERS as MULTIBAND
from ritmelli.features.voice.ops.noise_gate import noise_gate
from ritmelli.features.voice.ops.pitch import pitch
from ritmelli.features.voice.ops.radio import GENERATOR, radio
from ritmelli.features.voice.ops.sm58 import sm58

HEADER = struct.Struct("<IIddIIII5d")
MAGIC = 0x315A5652
VERSION = 1
LEVELED = 1
NO_GENERATOR = 0
RADIO = 18
LEVELER = (10 ** (-50 / 10), 0.99, 0.08, 10 ** (20 / 20), 0.23)
HIGHEST_CUT = 0.49
MOST_STAGES = 32


class DoesNotFit(ValueError): ...


def preset(effect: VoiceEffectDefinition, rate: float, /) -> bytes:
    rows = [row for stage in effect.stages for row in _rows(effect.id, stage, rate)]
    extra = [row for stage in effect.extra for row in _rows(effect.id, stage, rate)]
    longest = max(len(rows), len(extra))
    if longest > MOST_STAGES:
        raise DoesNotFit(f"{effect.id}: {longest} stages, over {MOST_STAGES}")
    if effect.extra and RADIO not in (code for code, _ in rows):
        raise ValueError(f"{effect.id}: an extra chain needs a radio stage.")
    gain = 10 ** (effect.compensation_db / 20)
    generator = GENERATOR if effect.extra else NO_GENERATOR
    head = HEADER.pack(
        MAGIC, VERSION, rate, gain, LEVELED, len(rows), len(extra), generator, *LEVELER
    )
    body = [struct.pack(f"<II{len(n)}d", code, len(n), *n) for code, n in rows + extra]
    return head + b"".join(body)


def _rows(name: str, stage: Stage, rate: float) -> list[tuple[int, list[float]]]:
    if stage.kind not in STAGES:
        raise ValueError(f"{name}: no stage {stage.kind}, only {', '.join(STAGES)}.")
    code, names, write = STAGES[stage.kind]
    if sorted(stage.numbers) != sorted(names):
        takes = ", ".join(names) or "no number"
        raise ValueError(f"{name}: a {stage.kind} stage takes {takes}.")
    written = _float32 if stage.kind in PEDALBOARD else float
    try:
        numbers = write(rate, *(written(stage.numbers[each]) for each in names))
    except ArithmeticError as error:
        raise ValueError(
            f"{name}: a {stage.kind} stage with {stage.numbers} fails: {error}"
        ) from error
    if numbers is None:
        raise DoesNotFit(f"{name}: a {stage.kind} stage does not fit {rate:g} Hz.")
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


def _butter(
    kind: str, above: list[float] | None, rate: float, hz: float, order: float
) -> list[float] | None:
    return butterworth(order, hz, kind, rate) if hz < HIGHEST_CUT * rate else above


def _butterworth_band(
    rate: float, low_hz: float, high_hz: float, order: float
) -> list[float] | None:
    high = min(high_hz, HIGHEST_CUT * rate)
    fits = low_hz < high
    return butterworth(order, [low_hz, high], "bandpass", rate) if fits else None


def _multiband(rate: float, *numbers: float) -> list[float] | None:
    fits = max(numbers[:CUTS]) < HIGHEST_CUT * rate
    return multiband(rate, *numbers) if fits else None


PEDALBOARD: dict[str, tuple[int, tuple[str, ...], Callable[..., list[float]]]] = {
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
STAGES: dict[str, tuple[int, tuple[str, ...], Callable[..., list[float] | None]]] = {
    **PEDALBOARD,
    "butterworth_lowpass": (1, ("hz", "order"), partial(_butter, "lowpass", [])),
    "butterworth_highpass": (1, ("hz", "order"), partial(_butter, "highpass", None)),
    "butterworth_band": (1, ("low_hz", "high_hz", "order"), _butterworth_band),
    "sm58": (2, ("taps",), sm58),
    "pitch": (4, ("semitones", "window", "crossfade"), pitch),
    "ring_mod": (5, ("hz", "mix"), _kept),
    "noise_gate": (6, ("floor_db",), noise_gate),
    "decimator": (7, ("hz",), decimator),
    "agc": (8, ("target_db", "gate_db", "ceiling_db"), agc),
    "multiband": (9, MULTIBAND, _multiband),
    "radio": (RADIO, (), radio),
    "fdn": (19, FDN, fdn),
    "half_band_distortion": (20, ("drive_db", "doublings", "taps"), half_band),
}
