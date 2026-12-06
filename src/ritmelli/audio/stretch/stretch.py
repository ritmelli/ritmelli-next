from collections.abc import Sequence
from typing import NamedTuple

import numpy as np
from numpy.typing import NDArray
from pedalboard import time_stretch
from scipy import signal

from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.stretch.tuning import (
    JOIN_S,
    LAG_WINDOW_S,
    RAMP_MIN_S,
    RAMP_RATE,
    WARM_JOIN_S,
    WARM_S,
)


class Stretched(NamedTuple):
    audio: NDArray[np.float32]
    positions: NDArray[np.float64]
    from_block: int
    ramp: int


def _positions(speed: NDArray[np.float64]) -> NDArray[np.float64]:
    return np.concatenate([[0.0], np.cumsum(speed)[:-1]])


def _curve(speed: float, held: int, ramp: int, target: int) -> NDArray[np.float64]:
    fall = 1 + np.cos(np.linspace(0.0, np.pi, ramp))
    half_lift = (target - speed * held - ramp) / fall.sum()
    return np.concatenate([np.full(held, speed), 1 + half_lift * fall])


def vinyl(x: NDArray[np.float32], at: NDArray[np.float64]) -> NDArray[np.float32]:
    y = np.empty((len(at), x.shape[1]), np.float32)
    last = len(x) - 1
    for start in range(0, len(at), RATE):
        p = at[start : start + RATE]
        i = np.floor(p).astype(np.int64)
        f = (p - i)[:, None]
        before, here = x[np.maximum(i - 1, 0)], x[i]
        after, later = x[np.minimum(i + 1, last)], x[np.minimum(i + 2, last)]
        bend = 3 * (here - after) + later - before
        curl = 2 * before - 5 * here + 4 * after - later + f * bend
        y[start : start + RATE] = here + 0.5 * f * (after - before + f * curl)
    return y


def pitch_back(
    y: NDArray[np.float32], speed: NDArray[np.float64]
) -> NDArray[np.float32]:
    return time_stretch(y.T, RATE, pitch_shift_in_semitones=-12 * np.log2(speed)).T


def stretch(
    x: NDArray[np.float32], speed: float, held: int, ramp: int, target: int, rest: int
) -> tuple[NDArray[np.float32], NDArray[np.float64]]:
    curve = _curve(speed, held, ramp, target)
    at = _positions(np.append(curve, np.ones(rest)))
    y = vinyl(x, at[: len(curve)])
    z = pitch_back(y, curve)
    m, window = len(y), int(LAG_WINDOW_S * RATE)
    fit = signal.correlate(z[m - window :, 0], y[m - window :, 0], "valid")
    lag = int(np.argmax(fit))
    z = z[lag : lag + m]
    join = int(JOIN_S * RATE)
    rise = np.linspace(0.0, 1.0, join)[:, None]
    z[-join:] = z[-join:] * (1 - rise) + y[-join:] * rise
    return z, at


def ramp_frames(speed: float) -> int:
    return int(max(abs(speed - 1) / RAMP_RATE, RAMP_MIN_S) * RATE)


def stretch_out(
    x: NDArray[np.float32], speed: float, ramp: int
) -> tuple[NDArray[np.float32], NDArray[np.float64]]:
    lift = 0.5 * (1 - np.cos(np.linspace(0.0, np.pi, ramp, endpoint=False)))
    rest = len(x) - 2 - (ramp + (speed - 1) * lift.sum())
    curve = np.concatenate([1 + (speed - 1) * lift, np.full(int(rest / speed), speed)])
    at = _positions(curve)
    y = vinyl(x, at)
    m, join = len(y), int(WARM_JOIN_S * RATE)
    z = pitch_back(y, curve)[:m]
    warm = min(m, int(WARM_S * RATE))
    joined = min(m, warm + join)
    rise = np.linspace(0.0, 1.0, join, dtype=np.float32)[: joined - warm, None]
    z[:warm] = y[:warm]
    z[warm:joined] = y[warm:joined] * (1 - rise) + z[warm:joined] * rise
    return z, at


def stretch_head(
    blocks: Sequence[NDArray[np.float32]], start: int, speed: float, held: int, pad: int
) -> Stretched | None:
    ramp = ramp_frames(speed)
    mean = (1 + speed) / 2
    goal = speed * held + ramp * mean
    target = round(goal / BLOCK) * BLOCK
    ramp = max(int(RAMP_MIN_S * RATE), ramp + round((target - goal) / mean))
    rest = -(pad + held + ramp) % BLOCK
    from_block = start + round((target + rest) / BLOCK)
    if from_block >= len(blocks):
        return None
    x = np.concatenate(blocks[start:from_block])
    end = len(x) - rest
    audio, at = stretch(x, speed, held, ramp, end, rest)
    return Stretched(np.concatenate([audio, x[end:]]), at, from_block, ramp)
