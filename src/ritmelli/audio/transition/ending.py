from collections.abc import Sequence
from typing import NamedTuple

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.messages import RATE
from ritmelli.audio.transition.tuning import FADE_DB, LOW_DB, SILENCE

BlockLevels = Sequence[tuple[float, int, float]]


class Ending(NamedTuple):
    end: float
    drop: float
    low: float


def unzipped(levels: BlockLevels) -> NDArray[np.float64]:
    return np.array(levels).reshape(len(levels), 3).T


def smoothed(rms: NDArray[np.float64]) -> NDArray[np.float64]:
    db = 20 * np.log10(np.maximum(rms, 1e-6))
    return np.convolve(np.pad(db, 25, mode="edge"), np.ones(51) / 51, mode="valid")


def ending(levels: BlockLevels) -> Ending | None:
    starts, frames, rms = unzipped(levels)
    sound = np.flatnonzero(rms > SILENCE)
    if not len(sound):
        return None
    last = sound[-1]
    end = float(starts[last] + frames[last] / RATE)
    smooth = smoothed(rms[: last + 1])
    usual = np.percentile(smooth, 90)
    drop = np.flatnonzero(smooth >= usual - FADE_DB)[-1]
    below = np.flatnonzero(smooth[drop:] < usual - LOW_DB)
    low = float(starts[drop + below[0]]) if len(below) else end
    return Ending(end, float(starts[drop]), low)


def beginning(levels: BlockLevels) -> float:
    starts, _, rms = unzipped(levels)
    sound = np.flatnonzero(rms > SILENCE)
    return float(starts[sound[0]]) if len(sound) else 0.0
