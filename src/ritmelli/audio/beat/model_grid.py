import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.beat.downbeat import Downbeat, Times
from ritmelli.audio.beat.grid import BeatGrid
from ritmelli.audio.beat.onsets import onsets
from ritmelli.audio.beat.period import scores, slow_octave, smooth
from ritmelli.audio.beat.tuning import (
    HOP,
    KICK_DECIDES,
    KICK_HZ,
    MODEL_LEAD,
    MODEL_STEADY,
)


def _steady(gaps: Times) -> bool:
    if len(gaps) < 4:
        return False
    within = np.abs(gaps / np.median(gaps) - 1) <= 0.08
    return bool(np.mean(within) >= MODEL_STEADY)


def model_grid(
    downbeat: Downbeat, x: NDArray[np.float32], rate: int
) -> BeatGrid | None:
    mono = x.mean(axis=1)
    beats, downbeats = downbeat.beats(mono, rate)
    gaps = np.diff(beats)
    if len(beats) < 8 or not _steady(gaps):
        return None
    in_beats = np.maximum(np.round(gaps / np.median(gaps)), 1)
    numbers: Times = np.r_[0, np.cumsum(in_beats)]
    step, start = map(float, np.polyfit(numbers, beats, 1))
    period = slow_octave(step, 1.0)
    anchor = float(downbeats[0] if len(downbeats) else beats[0])
    on_line = float(start + np.round((anchor - start) / step) * step)
    phase = (on_line - MODEL_LEAD) % period
    sides = np.array([phase, (phase + period / 2) % period])
    onset_rate = rate / HOP
    kick_onsets = smooth(onsets(mono, rate, KICK_HZ))
    hits = scores(kick_onsets, period * onset_rate, sides * onset_rate)
    if hits[0] < KICK_DECIDES * hits[1]:
        phase = float(sides[1])
    return BeatGrid(60 / period, period, phase, True, None)


def model_phase(
    downbeat: Downbeat, x: NDArray[np.float32], rate: int, period: float, near: float
) -> float | None:
    beats = downbeat.beats(x.mean(axis=1), rate)[0] - MODEL_LEAD
    if not _steady(np.diff(beats)):
        return None
    offsets = (beats - near + period / 2) % period - period / 2
    offsets = offsets[np.abs(offsets) < period / 4]
    return float((near + np.median(offsets)) % period) if len(offsets) >= 3 else None
