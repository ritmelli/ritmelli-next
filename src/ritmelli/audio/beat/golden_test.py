from collections.abc import Callable, Iterator
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray
from scipy import ndimage

from ritmelli.audio.beat import onsets, period
from ritmelli.audio.beat.tuning import HOP, KICK_HZ, SNARE_HIGH_HZ, SNARE_LOW_HZ
from ritmelli.audio.messages import RATE

GOLDEN = Path(__file__).with_name("golden.npz")
SECONDS = 20
ONSET_RATE = RATE / HOP
CLAP = (0.08, 1500, 5000, 0.03)
AUTOCORRELATIONS = (
    (600, 0.0, {93: 1.0}),
    (300, 0.0, {70: 1.0}),
    (600, 0.0, {93: 1.0, 186: 1.0, 372: 1.0, 60: 0.5}),
    (600, -1.0, {50: 0.0, 51: 0.0, 100: 1.0, 200: 1.0, 70: -0.5}),
    (600, 0.0, {30: 1, 34: 1, 38: 1, 42: 1, 46: 1, 50: 1, 70: 0.1, 140: 1, 280: 1}),
    (600, 0.0, {47: 1.0, 80: 0.2, 160: 0.5, 320: 0.5}),
    (600, 0.0, {47: 1.0, 80: 0.2, 320: 1.5}),
    (600, 0.0, {33: 1.0, 66: 1.0}),
)
Call = tuple[str, Callable[..., object], tuple[object, ...]]


def _hit(seconds: float, low: float, high: float, decay: float) -> NDArray[np.float64]:
    t = np.arange(round(seconds * RATE)) / RATE
    sweep = low * t + (high - low) * t * t / (2 * seconds)
    return np.sin(2 * np.pi * sweep) * np.exp(-t / decay)


def _at(times: NDArray[np.float64], hit: NDArray[np.float64]) -> NDArray[np.float64]:
    x = np.zeros(SECONDS * RATE)
    for start in np.round(times[times < SECONDS] * RATE).astype(int):
        piece = hit[: len(x) - start]
        x[start : start + len(piece)] += piece
    return x


def _beats(bpm: float, offset: float) -> NDArray[np.float64]:
    return np.arange(offset, SECONDS, 60 / bpm)


def signals() -> dict[str, NDArray[np.float32]]:
    click, kick = _hit(0.02, 200, 9000, 0.004), _hit(0.15, 150, 50, 0.05)
    kick[: len(click)] += 0.3 * click
    bar = np.arange(0.0, SECONDS, 2.0)
    made = {
        "clicks_120": _at(_beats(120, 0), click),
        "bass_offbeat_90": _at(_beats(90, 0), kick)
        + 0.5 * _at(_beats(90, 1 / 3), _hit(0.3, 55, 55, 1)),
        "tresillo_snare_120": _at(np.r_[bar, bar + 0.75, bar + 1.5], kick)
        + 0.15 * _at(np.r_[bar + 0.5, bar + 1.5], _hit(*CLAP)),
        "tone": np.tile(np.sin(np.pi * np.arange(512) / 51.2), SECONDS * RATE // 512),
        "silence": np.zeros(SECONDS * RATE),
        "clicks_70_weak": _at(_beats(70, 0), click)
        + 0.3 * _at(_beats(70, 3 / 7), click),
    }
    return {name: (0.5 * x).astype(np.float32) for name, x in made.items()}


def onset_calls() -> Iterator[Call]:
    found = signals()
    odd = [
        (f"bass_at_{rate}", found["bass_offbeat_90"], rate) for rate in (2048, 51201)
    ]
    for name, x, rate in [*((name, x, RATE) for name, x in found.items()), *odd]:
        yield f"{name}/onsets", onsets.onsets, (x, rate)
        yield f"{name}/kick", onsets.onsets, (x, rate, KICK_HZ)
        yield f"{name}/snare", onsets.onsets, (x, rate, SNARE_HIGH_HZ, SNARE_LOW_HZ)
        yield f"{name}/percussive_bass", onsets.percussive_bass, (x, rate)
        yield f"{name}/ac", onsets.autocorrelation, (onsets.onsets(x, rate),)


def period_calls() -> Iterator[Call]:
    for name, x in signals().items():
        o = onsets.onsets(x, RATE)
        yield f"{name}/guesses", period.guesses, (onsets.autocorrelation(o), ONSET_RATE)
        yield f"{name}/smooth", period.smooth, (o,)
        for lag in (46.875, 62.5, 80.25):
            yield f"{name}/comb/{lag}", period.comb, (o, lag, True, None)
            yield f"{name}/comb_near/{lag}", period.comb, (o, lag, False, lag / 3)
            yield f"{name}/snare/{lag}", period.snare, (x, RATE, lag)
    for i, (size, base, at) in enumerate(AUTOCORRELATIONS):
        ac = np.full(size, base)
        ac[list(at)] = list(at.values())
        yield f"guesses/{i}", period.guesses, (ac, ONSET_RATE)
    k = np.arange(1501)
    triangle = 25 - np.abs((k - 17 + 25) % 50 - 25.0) + k / 1501
    yield "triangle", period.scores, (triangle, 50.0, np.arange(0.0, 50.0, 0.25))
    for near in (None, 10.0):
        yield f"triangle/{near}", period.comb, (triangle, 50.0, False, near)
    for bpm in (84.375, 75.0):
        claps = (0.5 * _at(_beats(bpm, 0), _hit(*CLAP))).astype(np.float32)
        for size in (48000, 104960, 105472, 144000, SECONDS * RATE):
            yield f"claps_{bpm}/{size}", period.snare, (claps[:size], RATE, 50.0)
    for i, lag in enumerate(np.linspace(20.0, 200.0, 61)):
        yield f"slow_octave/{i}", period.slow_octave, (lag, ONSET_RATE)
    for i, ratio in enumerate(np.linspace(0.3, 2.2, 77)):
        yield f"agrees/{i}", period.agrees, (100.0 * ratio, 100.0)


@pytest.mark.parametrize("calls", [onset_calls, period_calls])
def test_each_function_of_the_module_gives_what_v0_7_0_gave(
    calls: Callable[[], Iterator[Call]],
) -> None:
    with np.load(GOLDEN) as golden:
        for key, function, args in calls():
            got = np.asarray(function(*args), float)
            np.testing.assert_allclose(got, golden[key], 1e-5, 1e-5, err_msg=key)


def test_the_bass_median_runs_in_pieces(monkeypatch: pytest.MonkeyPatch) -> None:
    shapes: list[tuple[int, ...]] = []
    whole = ndimage.median_filter

    def piece(image: NDArray[np.float32], size: tuple[int, int]) -> NDArray[np.float32]:
        shapes.append(image.shape)
        return whole(image, size=size)

    monkeypatch.setattr(ndimage, "median_filter", piece)
    onsets.percussive_bass(np.zeros(SECONDS * RATE, np.float32), RATE)
    assert shapes == [(15, 108)] * 2 + [(15, 116)] * 34 + [(15, 80)] * 2
