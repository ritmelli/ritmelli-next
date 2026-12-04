from collections.abc import Mapping
from typing import Any

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.beat.downbeat import BANK, Downbeat, spectrogram
from ritmelli.audio.messages import RATE

EDGE = 6


class Echo:
    def __init__(self, tagged: bool) -> None:
        self.tagged = tagged
        self.shapes: list[tuple[int, ...]] = []

    def __call__(self, feed: Mapping[str, NDArray[Any]]) -> list[NDArray[Any]]:
        x = feed["spect"]
        self.shapes.append(x.shape)
        if self.tagged:
            return [np.full((1, x.shape[1]), len(self.shapes))] * 2
        return [x[:, :, 0], x[:, :, 1]]


def frames(n: int) -> NDArray[np.float32]:
    index = np.arange(n, dtype=np.float32)
    return np.stack([index, -index], axis=1)


def planted(beat: dict[int, float], downbeat: dict[int, float]) -> Downbeat:
    def run(feed: Mapping[str, NDArray[Any]]) -> list[NDArray[Any]]:
        found = [np.full((1, feed["spect"].shape[1]), -1.0) for _ in "bd"]
        for logits, wanted in zip(found, (beat, downbeat), strict=True):
            for frame, logit in wanted.items():
                logits[0, EDGE + frame] = logit
        return found

    return Downbeat(run)


def test_the_mel_bank_is_the_one_of_beat_this() -> None:
    assert BANK.shape == (513, 128)
    assert BANK.dtype == np.float32
    assert BANK.sum(dtype=np.float64) == pytest.approx(502.2056888, rel=1e-7)
    np.testing.assert_allclose(
        BANK.sum(axis=0)[[0, 63, 127]], [1.15701407, 2.44909555, 13.10398257], 1e-7
    )
    assert np.flatnonzero(BANK[:, 0]).tolist() == [2, 3]
    assert np.flatnonzero(BANK[:, 127]).tolist() == list(range(485, 511))


def test_the_low_pass_keeps_the_last_band_as_the_model_heard_it() -> None:
    t = np.arange(2 * RATE) / RATE
    sweep = np.sin(2 * np.pi * (9000 * t + 750 * t * t)).astype(np.float32)
    spect = spectrogram(sweep, RATE)
    assert spect.shape == (101, 128)
    assert spect.dtype == np.float32
    assert spect[:, -1].mean(dtype=np.float64) == pytest.approx(1.483125, rel=1e-5)
    assert spect.sum(dtype=np.float64) == pytest.approx(2434.784333, rel=1e-6)
    assert spect[0].sum(dtype=np.float64) == pytest.approx(542.369557, rel=1e-6)


def test_a_stretch_runs_in_chunks_of_30_s_with_their_edges() -> None:
    for n, lengths in ((500, [512]), (1489, [1500] * 2)):
        echo = Echo(tagged=False)
        beat, downbeat = Downbeat(echo).logits(frames(n))
        assert echo.shapes == [(1, length, 2) for length in lengths]
        assert beat.tolist() == list(range(n))
        assert downbeat.tolist() == [-each for each in range(n)]


def test_where_chunks_overlap_the_earlier_chunk_wins() -> None:
    echo = Echo(tagged=True)
    beat, downbeat = Downbeat(echo).logits(frames(3037))
    assert echo.shapes == [(1, 1500, 2)] * 3
    assert np.flatnonzero(np.diff(beat)).tolist() == [1487, 2975]
    assert beat[[0, 1488, 2976]].tolist() == [3.0, 2.0, 1.0]
    assert downbeat.tolist() == beat.tolist()


def test_the_beats_are_the_peaks_and_each_downbeat_moves_to_the_nearest() -> None:
    silence = np.zeros(2 * RATE, np.float32)
    beat = {10: 3.0, 11: 3.0, 30: 2.0, 31: 1.0, 40: 0.5, 45: -0.5, 52: 0.0}
    beat |= {60: 2.0, 63: 3.0, 70: 2.0, 72: 2.0, 80: 2.0, 84: 3.0, 90: 3.0, 94: 2.0}
    found = planted(beat, {12: 1.0, 58: 1.0, 61: 1.0}).beats(silence, RATE)
    peak_frames = [10.5, 30, 40, 63, 70, 72, 80, 84, 90, 94]
    assert found[0].tolist() == [frame / 50 for frame in peak_frames]
    assert found[1].tolist() == [10.5 / 50, 63 / 50]
    alone = planted({}, {20: 1.0}).beats(silence, RATE)
    assert [each.tolist() for each in alone] == [[], [0.4]]
