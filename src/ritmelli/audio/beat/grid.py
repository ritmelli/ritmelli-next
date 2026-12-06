from typing import NamedTuple

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.beat.onsets import (
    Spectrum,
    autocorrelation,
    onsets,
    percussive_bass,
    spectrum,
)
from ritmelli.audio.beat.period import (
    agrees,
    comb,
    guesses,
    scores,
    slow_octave,
    smooth,
    snare,
)
from ritmelli.audio.beat.tuning import (
    HOP,
    KICK_DECIDES,
    KICK_HZ,
    PEAK_MIN,
    RIVAL_MAX,
    SNARE_MARGIN,
    SNARE_SWAP,
)

Mono = NDArray[np.float32]
Curve = NDArray[np.float64]
Tempos = tuple[float, float]


class BeatGrid(NamedTuple):
    bpm: float
    period: float
    phase: float
    firm: bool
    reason: str | None


def _halves(mono: Mono) -> tuple[Mono, Mono]:
    half = len(mono) // 2
    return mono[:half], mono[half:]


def _tempos(ac: Curve, onset_rate: float) -> tuple[Tempos, float]:
    strongest, bar, peak = guesses(ac, onset_rate)
    return (60 * onset_rate / strongest, 60 * onset_rate / bar), peak


def _slow_lag(bpm: float, onset_rate: float) -> float:
    return slow_octave(60 * onset_rate / bpm, onset_rate)


def _swap_peak(
    halves: list[Spectrum], rate: int, ac: Curve, other: float
) -> float | None:
    lag = _slow_lag(other, rate / HOP)
    if not all(agrees(snare(part, rate, lag)[0], other) for part in halves):
        return None
    axis = np.arange(len(ac))
    return float(max(np.interp(lag, axis, ac), np.interp(lag / 2, axis, ac)))


def _by_snare(
    whole: Spectrum,
    halves: list[Spectrum],
    rate: int,
    ac: Curve,
    tempos: Tempos,
    half_tempos: list[Tempos],
    peak: float,
) -> tuple[float, float] | None:
    strongest, bar = tempos
    other, margin = snare(whole, rate, _slow_lag(bar, rate / HOP))
    if margin >= SNARE_SWAP:
        swap_peak = _swap_peak(halves, rate, ac, other)
        return None if swap_peak is None else (other, swap_peak)
    tied = agrees(other, strongest) and margin >= SNARE_MARGIN
    each = all(any(agrees(bpm, strongest) for bpm in pair) for pair in half_tempos)
    return (strongest, peak) if tied and each else None


def decides(hits: Curve) -> bool:
    return bool(hits.min() <= KICK_DECIDES * hits.max())


def _kick_side(whole: Spectrum, rate: int, lag: float, at: float) -> tuple[float, bool]:
    sides = np.array([at, (at + lag / 2) % lag])
    hits = scores(smooth(onsets(whole, rate, KICK_HZ)), lag, sides)
    if not decides(hits):
        hits = scores(smooth(percussive_bass(whole, rate)), lag, sides)
    if not decides(hits):
        return at, False
    return float(sides[int(np.argmax(hits))]), True


def _guesses_doubt(tempos: Tempos, half_tempos: list[Tempos]) -> str | None:
    strongest, bar = tempos
    if not agrees(strongest, bar):
        return "guesses_disagree"
    steady = all(agrees(half_bar, bar) for _, half_bar in half_tempos)
    return None if steady else "halves_disagree"


def _beat_doubt(peak: float, rival: float, kick_decided: bool) -> str | None:
    if peak < PEAK_MIN:
        return "weak_beat"
    return "ambiguous_phase" if rival > RIVAL_MAX and not kick_decided else None


def _snare_doubt(whole: Spectrum, rate: int, lag: float) -> str | None:
    return "snare_disagrees" if snare(whole, rate, lag)[1] > SNARE_MARGIN else None


def measure(x: NDArray[np.float32], rate: int) -> BeatGrid:
    mono: Mono = x.mean(axis=1)
    onset_rate = rate / HOP
    whole = spectrum(mono)
    halves = [spectrum(part) for part in _halves(mono)]
    o = onsets(whole, rate)
    ac = autocorrelation(o)
    tempos, peak = _tempos(ac, onset_rate)
    half_tempos = [
        _tempos(autocorrelation(onsets(part, rate)), onset_rate)[0] for part in halves
    ]
    picked = _by_snare(whole, halves, rate, ac, tempos, half_tempos, peak)
    bpm, peak = picked or (tempos[1], peak)
    lag, at, _, rival = comb(o, _slow_lag(bpm, onset_rate), True, None)
    at, kick_decided = _kick_side(whole, rate, lag, at)
    reason = _beat_doubt(peak, rival, kick_decided)
    if not picked:
        reason = _guesses_doubt(tempos, half_tempos) or reason
        reason = reason or _snare_doubt(whole, rate, lag)
    return BeatGrid(
        60 * onset_rate / lag, lag / onset_rate, at / onset_rate, reason is None, reason
    )


def phase(
    x: NDArray[np.float32], rate: int, period: float, near: float
) -> tuple[float, float]:
    onset_rate = rate / HOP
    o = onsets(spectrum(x.mean(axis=1)), rate)
    lag = period * onset_rate
    at = comb(o, lag, False, near * onset_rate)[1]
    return at / onset_rate, comb(o, lag, False, None)[2]
