import math

import numpy as np
from numpy.typing import NDArray
from scipy import signal

from ritmelli.audio.beat.downbeat import Downbeat
from ritmelli.audio.beat.model_grid import steady
from ritmelli.audio.messages import CHANNELS, RATE
from ritmelli.audio.transition.handover import Handover, handover
from ritmelli.audio.transition.render import HIGH_PASS
from ritmelli.audio.transition.tuning import (
    CUT_BEFORE_S,
    CUT_RAMP_S,
    ECHO_FALL,
    ECHO_IN_S,
    ECHO_LEVEL,
    ECHO_REPEATS,
    HIT_BEATS,
    HIT_DB,
    HIT_DROP_BEATS,
    USUAL_BEATS,
)

Heard = tuple[float, NDArray[np.float32]]


def peak(heard: Heard, beat: float) -> float | None:
    start, x = heard
    on = round((beat - start) * RATE) - RATE // 20
    if on < 0 or on + RATE // 5 > len(x):
        return None
    mono = x[on : on + RATE // 5].mean(axis=1)
    return 10 * math.log10(max(1e-10, np.square(np.split(mono, 20)).mean(axis=1).max()))


def last_hit(heard: Heard, beat: float, period: float, drop: float) -> float | None:
    peaks = (peak(heard, beat - back * period) for back in range(2, int(USUAL_BEATS)))
    usual = [p for p in peaks if p is not None]
    if len(usual) < 8:
        return None
    floor = np.percentile(usual, 75) - HIT_DB
    lowest = drop - HIT_DROP_BEATS * period
    hits = (beat - back * period for back in range(1, int(HIT_BEATS) + 1))
    loud = (
        hit
        for hit in hits
        if hit >= lowest and (level := peak(heard, hit)) is not None and level >= floor
    )
    return next(loud, None)


def played_beat(
    downbeat: Downbeat | None, x: NDArray[np.float32], period: float
) -> float:
    if downbeat is None:
        return period
    gaps = np.diff(downbeat.beats(x.mean(axis=1), RATE)[0])
    return float(np.median(gaps)) if steady(gaps) else period


def cut_echo(heard: Heard, hit: float, beat: float, offset: int) -> NDArray[np.float64]:
    start, x = heard
    first, last = (round((t - start) * RATE) for t in (hit - beat, hit - CUT_BEFORE_S))
    ramp, rise = round(CUT_RAMP_S * RATE), round(ECHO_IN_S * RATE)
    shape = np.ones(last - first)
    shape[-ramp:] = np.cos(np.arange(ramp) / ramp * (np.pi / 2))
    shape[:rise] *= np.arange(rise) / rise
    once = signal.sosfilt(HIGH_PASS, x[first:last] * shape[:, None], axis=0)
    every = round(beat * RATE)
    echo = np.zeros((offset + (int(ECHO_REPEATS) - 1) * every + len(once), CHANNELS))
    for back in range(int(ECHO_REPEATS)):
        put = offset + back * every
        echo[put : put + len(once)] += once * ECHO_LEVEL * ECHO_FALL**back
    return echo


def cut(
    heard: Heard,
    starts: NDArray[np.float64],
    file_end: float,
    at: float,
    hit: float,
    beat: float,
) -> tuple[Handover, int, int, NDArray[np.float64]]:
    early = min(at, hit - CUT_BEFORE_S - CUT_RAMP_S)
    hand = handover(starts, file_end, early)
    fall, offset, begins = (
        hand.silent_frames + round((t - early) * RATE)
        for t in (hit - CUT_BEFORE_S, hit, at)
    )
    hold = fall - round(CUT_RAMP_S * RATE)
    echo = cut_echo(heard, hit, beat, offset)
    return hand._replace(silent_frames=begins), fall, hold, echo
