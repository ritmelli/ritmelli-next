import math

from ritmelli.audio.messages import RATE
from ritmelli.audio.stretch.stretch import ramp_frames
from ritmelli.audio.transition.tuning import (
    END_CUT_S,
    HARD_OVERLAP_S,
    HARD_TAIL_S,
    OUT_SPEED_MAX,
    PHASE_BEFORE_S,
    PHASE_MIN_S,
    RAMP_CLEAR_S,
    TEMPO_MAX,
)


def ratio(period_out: float, period_in: float) -> float:
    speeds = (period_in / (period_out * m) for m in (0.5, 1.0, 2.0))
    return min(speeds, key=lambda speed: abs(math.log(speed)))


def speed_out(speed: float) -> float | None:
    out = (1 + TEMPO_MAX if speed > 1 else 1 - TEMPO_MAX) / speed
    return None if abs(out - 1) > OUT_SPEED_MAX else out


def ramp_out(speed: float, turn: float) -> tuple[int, float]:
    frames = ramp_frames(speed)
    played = frames * (1 + speed) / 2 / RATE
    return frames, turn - PHASE_BEFORE_S - RAMP_CLEAR_S - played


def phase_excerpt_start(before: float, swap: float) -> float:
    return min(before, swap - int(PHASE_MIN_S * RATE))


def last_beat(beat: float, period: float, first: float, end: float, low: float) -> int:
    heard = low if end - low <= HARD_TAIL_S else end
    k = math.ceil((heard - HARD_OVERLAP_S - beat) / period)
    while beat + k * period - first < heard - END_CUT_S:
        k += 1
    return k


def nearest_beat(beat: float, period: float, time: float) -> float:
    return beat + round((time - beat) / period) * period


def on_grid(beat: float, period: float, target: float, first: float) -> float:
    return nearest_beat(beat, period, target + first) - first


def bass_swap(
    beat: float, period: float, swap: float, start: float, pad: int, rate: float
) -> tuple[float, int, int]:
    at = nearest_beat(beat, period, swap)
    since = max(pad, pad + int((at - start - period / 4) * rate))
    return at, since, since + int(period / 2 * rate)
