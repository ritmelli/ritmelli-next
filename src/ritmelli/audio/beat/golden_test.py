from collections.abc import Callable, Iterator
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray
from scipy import ndimage

from ritmelli.audio.beat import grid, onsets, period
from ritmelli.audio.beat.tuning import HOP, SNARE_HIGH_HZ, SNARE_LOW_HZ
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
OLD_REASONS = {"judges disagree": "guesses_disagree", "weak beat": "weak_beat"}


def hit(
    seconds: float, start_hz: float, end_hz: float, decay: float
) -> NDArray[np.float64]:
    t = np.arange(round(seconds * RATE)) / RATE
    sweep = start_hz * t + (end_hz - start_hz) * t * t / (2 * seconds)
    return np.sin(2 * np.pi * sweep) * np.exp(-t / decay)


def placed(
    times: NDArray[np.float64], sound: NDArray[np.float64]
) -> NDArray[np.float64]:
    x = np.zeros(SECONDS * RATE)
    for start in np.round(times * RATE).astype(int):
        x[start : start + len(sound)] += sound
    return x


def _beats(bpm: float, offset: float) -> NDArray[np.float64]:
    return np.arange(offset, SECONDS, 60 / bpm)


def signals() -> dict[str, NDArray[np.float32]]:
    click, kick = hit(0.02, 200, 9000, 0.004), hit(0.15, 150, 50, 0.05)
    kick[: len(click)] += 0.3 * click
    bar = np.arange(0.0, SECONDS, 2.0)
    made = {
        "clicks_120": placed(_beats(120, 0), click),
        "bass_offbeat_90": placed(_beats(90, 0), kick)
        + 0.5 * placed(_beats(90, 1 / 3), hit(0.3, 55, 55, 1)),
        "tresillo_snare_120": placed(np.r_[bar, bar + 0.75, bar + 1.5], kick)
        + 0.15 * placed(np.r_[bar + 0.5, bar + 1.5], hit(*CLAP)),
        "tone": np.tile(np.sin(np.pi * np.arange(512) / 51.2), SECONDS * RATE // 512),
        "silence": np.zeros(SECONDS * RATE),
        "clicks_70_weak": placed(_beats(70, 0), click)
        + 0.3 * placed(_beats(70, 3 / 7), click),
    }
    return {name: (0.5 * x).astype(np.float32) for name, x in made.items()}


def onset_calls() -> Iterator[Call]:
    found = signals()
    odd = [
        (f"bass_at_{rate}", found["bass_offbeat_90"], rate) for rate in (2048, 51201)
    ]
    for name, x, rate in [*((name, x, RATE) for name, x in found.items()), *odd]:
        z = onsets.spectrum(x)
        yield f"{name}/onsets", onsets.onsets, (z, rate)
        yield f"{name}/snare", onsets.onsets, (z, rate, SNARE_HIGH_HZ, SNARE_LOW_HZ)
        yield f"{name}/percussive_bass", onsets.percussive_bass, (z, rate)
        yield f"{name}/ac", onsets.autocorrelation, (onsets.onsets(z, rate),)


def period_calls() -> Iterator[Call]:
    for name, x in signals().items():
        z = onsets.spectrum(x)
        o = onsets.onsets(z, RATE)
        yield f"{name}/guesses", period.guesses, (onsets.autocorrelation(o), ONSET_RATE)
        yield f"{name}/smooth", period.smooth, (o,)
        for lag in (62.5, 80.25):
            yield f"{name}/comb/{lag}", period.comb, (o, lag, True, None)
            yield f"{name}/comb_near/{lag}", period.comb, (o, lag, False, lag / 3)
            yield f"{name}/snare/{lag}", period.snare, (z, RATE, lag)
    for i, (size, base, at) in enumerate(AUTOCORRELATIONS):
        ac = np.full(size, base)
        ac[list(at)] = list(at.values())
        yield f"guesses/{i}", period.guesses, (ac, ONSET_RATE)
    k = np.arange(1501)
    triangle = 25 - np.abs((k - 17 + 25) % 50 - 25.0) + k / 1501
    yield "triangle", period.scores, (triangle, 50.0, np.arange(0.0, 50.0, 0.25))
    yield "triangle/48.0", period.comb, (triangle, 50.0, False, 48.0)
    claps = (0.5 * placed(_beats(75.0, 0), hit(*CLAP))).astype(np.float32)
    for size in (104960, 105472, 144000):
        yield f"claps/{size}", period.snare, (onsets.spectrum(claps[:size]), RATE, 50.0)
    for i, lag in enumerate(np.linspace(20.0, 200.0, 61)):
        yield f"slow_octave/{i}", period.slow_octave, (lag, ONSET_RATE)
    for i, ratio in enumerate(np.linspace(0.3, 2.2, 77)):
        yield f"agrees/{i}", period.agrees, (100.0 * ratio, 100.0)


def test_the_grid_and_its_phase_give_what_v0_7_0_gave() -> None:
    with np.load(GOLDEN) as golden:
        for name, x in signals().items():
            both = np.stack((x, x), axis=1)
            found = grid.measure(both, RATE)
            said, colon, _ = str(golden[f"{name}/measure_reason"]).partition(":")
            assert found.reason == (OLD_REASONS[said] if colon else None), name
            measured = golden[f"{name}/measure"]
            np.testing.assert_allclose(found[:4], measured, 1e-5, 1e-5, err_msg=name)
            beat = grid.phase(both, RATE, measured[1], measured[2])
            np.testing.assert_allclose(
                beat, golden[f"{name}/phase"], 1e-5, 1e-5, err_msg=name
            )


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
    onsets.percussive_bass(onsets.spectrum(np.zeros(SECONDS * RATE, np.float32)), RATE)
    assert shapes == [(15, 108)] * 2 + [(15, 116)] * 34 + [(15, 80)] * 2
