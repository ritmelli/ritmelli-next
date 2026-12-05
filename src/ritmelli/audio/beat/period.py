import numpy as np
from numpy.typing import NDArray
from scipy import signal

from ritmelli.audio.beat.onsets import autocorrelation, onsets
from ritmelli.audio.beat.tuning import (
    AGREE,
    BPM_CENTER,
    BPM_MAX,
    BPM_MIN,
    HOP,
    NEAR,
    OCTAVE_SPREAD,
    SLOW_BPM,
    SNARE_HIGH_HZ,
    SNARE_LOW_HZ,
)

Curve = NDArray[np.float64]
Fit = tuple[float, float, float, float]


def guesses(ac: Curve, onset_rate: float) -> tuple[float, float, float]:
    per_minute = 60 * onset_rate
    longest = min(int(per_minute / BPM_MIN) + 1, len(ac) // 4)
    lags = np.arange(int(per_minute / BPM_MAX), longest)
    octaves = np.log2(per_minute / lags / BPM_CENTER) / OCTAVE_SPREAD
    weight = np.exp(-0.5 * octaves**2)
    weighted = ac[lags] * weight
    strongest = int(np.argmax(weighted))
    inner = weighted[1:-1]
    local_peak = np.r_[False, (inner > weighted[:-2]) & (inner >= weighted[2:]), False]
    peaks = np.nonzero(local_peak)[0]
    peaks = peaks[np.argsort(-weighted[peaks])][:6]
    if not len(peaks):
        peaks = np.array([strongest])
    axis = np.arange(len(ac))
    bars = [
        sum(np.interp(lags[i] * m, axis, ac) for m in (1, 2, 4)) * weight[i]
        for i in peaks
    ]
    bar = lags[peaks[int(np.argmax(bars))]]
    return float(lags[strongest]), float(bar), float(ac[lags[strongest]])


def slow_octave(lag: float, onset_rate: float) -> float:
    per_minute = 60 * onset_rate
    while per_minute / lag >= 2 * SLOW_BPM:
        lag *= 2
    while per_minute / lag < SLOW_BPM:
        lag /= 2
    return lag


def agrees(a: float, b: float) -> bool:
    return min(abs(a / b * m - 1) for m in (0.5, 1.0, 2.0)) <= AGREE


def smooth(o: Curve) -> Curve:
    window = signal.get_window(("gaussian", 1.2), 7, fftbins=False)
    return np.convolve(o, window, mode="same")


def scores(o: Curve, period: float, phases: Curve) -> Curve:
    k = np.arange(int((len(o) - 1 - period) // period) + 1)
    beats = phases[:, None] + k[None, :] * period
    return np.interp(beats, np.arange(len(o)), o).mean(axis=1)


def _best_phase(o: Curve, period: float, near: float | None) -> Fit:
    phases = np.arange(0.0, period, 0.25)
    score = scores(o, period, phases)
    if near is not None:
        d = np.abs(phases - near)
        score = np.where(np.minimum(d, period - d) <= NEAR * period, score, -1.0)
    i = int(np.argmax(score))
    d = np.abs(phases - phases[i])
    far = np.minimum(d, period - d) > 0.15 * period
    top = float(score[i])
    rival = float(score[far].max()) / top if top else np.nan
    return period, float(phases[i]), top, rival


def comb(o: Curve, lag: float, refine: bool, near: float | None) -> Fit:
    o = smooth(o)
    periods = lag * np.linspace(0.99, 1.01, 41) if refine else [lag]
    found = (_best_phase(o, float(p), near) for p in periods)
    period, phase, top, rival = max(found, key=lambda each: each[2])
    return period, phase, top / (float(o.mean()) + 1e-9), rival


def snare(x: NDArray[np.float32], rate: int, lag: float) -> tuple[float, float]:
    onset_rate = rate / HOP
    ac = autocorrelation(onsets(x, rate, SNARE_HIGH_HZ, SNARE_LOW_HZ))
    axis = np.arange(len(ac))
    ratios = (1.0, 4 / 3, 3 / 4)
    hits: list[float] = []
    for ratio in ratios:
        bar = slow_octave(lag * ratio, onset_rate)
        fits = 4 * bar < len(ac) - 1
        hits.append(sum(np.interp(bar * m, axis, ac) for m in (2, 4)) if fits else -1.0)
    i = int(np.argmax(hits))
    return 60 * onset_rate / (lag * ratios[i]), hits[i] / max(hits[0], 1e-3)
