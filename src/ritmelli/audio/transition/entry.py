import numpy as np

from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.transition.beats import nearest_beat
from ritmelli.audio.transition.ending import BlockLevels, smoothed, unzipped
from ritmelli.audio.transition.tuning import (
    BODY_DB,
    BODY_MAX_S,
    BODY_STAYS_S,
    DJ_BEATS,
    DJ_MAX_BEATS,
    DJ_MAX_S,
    DJ_MIN_BEATS,
    LOW_DB,
    LOW_INTRO_BEATS,
    LOW_INTRO_S,
)


def level(levels: BlockLevels, start: float, end: float) -> float:
    starts, _, rms = unzipped(levels)
    inside = (starts >= start) & (starts < end)
    usual = np.percentile(smoothed(rms), 90)
    return float(10 * np.log10((rms[inside] ** 2).mean() + 1e-12) - usual)


def body(levels: BlockLevels, start: float) -> float | None:
    starts, _, rms = unzipped(levels)
    smooth = smoothed(rms)
    near = smooth >= np.percentile(smooth, 90) - BODY_DB
    stays = int(BODY_STAYS_S * RATE / BLOCK)
    candidates = np.flatnonzero(
        near & (starts >= start) & (starts <= start + BODY_MAX_S)
    )
    return next(
        (float(starts[i]) for i in candidates if near[i : i + stays].all()), None
    )


def quiet_start(levels: BlockLevels, start: float) -> bool:
    return level(levels, start, start + LOW_INTRO_S) < -LOW_DB


def low_intro(levels: BlockLevels, start: float, period: float) -> bool:
    found = body(levels, start) if quiet_start(levels, start) else None
    return found is not None and found - start >= LOW_INTRO_BEATS * period


def dj_entry(
    levels: BlockLevels,
    start: float,
    period_out: float,
    period_in: float,
    speed: float,
    beat_in: float,
) -> tuple[int, float, float | None]:
    if not quiet_start(levels, start):
        return 0, start, None
    found = body(levels, start)
    if found is None:
        return int(DJ_BEATS), start, None
    top = int(DJ_MAX_BEATS)
    while top * period_out > DJ_MAX_S:
        top -= 4
    on_beat = nearest_beat(beat_in, period_in, found)
    bars = round((on_beat - start) / (speed * period_out) / 4)
    beats = max(int(DJ_MIN_BEATS), min(top, bars * 4))
    begins = on_beat - beats * period_out * speed
    if begins < start - 1e-6:
        return beats, start, None
    return beats, begins, on_beat
