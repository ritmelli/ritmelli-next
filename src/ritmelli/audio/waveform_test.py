import math

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.messages import BLOCK, CHANNELS, RATE
from ritmelli.audio.waveform import Accumulator, columns


def tone(hz: float, amplitude: float, seconds: float, rate: int) -> NDArray[np.float32]:
    t = np.arange(round(seconds * rate)) / rate
    return (amplitude * np.sin(2 * np.pi * hz * t)).astype(np.float32)


def noise(seconds: float, seed: int) -> NDArray[np.float32]:
    shape = (round(seconds * RATE), CHANNELS)
    return np.random.default_rng(seed).normal(0, 0.1, shape).astype(np.float32)


def test_a_tone_on_each_edge_lights_only_the_band_above_it() -> None:
    lit = [
        columns(tone(hz, 0.003, 1 / 30, RATE), RATE)[0].tolist()
        for hz in (30, 210, 2010, 6000)
    ]
    assert lit == [[24, 0, 0], [0, 24, 0], [0, 0, 24], [0, 0, 0]]


def test_a_band_takes_a_byte_from_minus_60_db_up_to_0_db() -> None:
    levels = (10 ** (-59 / 20) * math.sqrt(2), 1.0, 2.0)
    sound = np.concatenate([tone(990, level, 1 / 30, RATE) for level in levels])
    assert columns(sound, RATE)[:, 1].tolist() == [4, 242, 255]


def test_the_same_song_at_12_and_48_khz_gives_30_columns_a_second_alike() -> None:
    def song(rate: int) -> NDArray[np.float32]:
        mix = tone(100, 0.3, 2.5, rate) + tone(700, 0.1, 2.5, rate)
        mix += tone(3100, 0.03, 2.5, rate)
        return mix * np.linspace(0, 1, len(mix), dtype=np.float32)

    fine, coarse = columns(song(RATE), RATE), columns(song(12000), 12000)
    assert fine.shape == coarse.shape == (75, 3)
    assert np.abs(fine.astype(np.int16) - coarse).max() <= 1


def test_the_columns_are_worked_out_one_second_at_a_time(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows: list[int] = []
    rfft = np.fft.rfft

    def counted(pieces: NDArray[np.float32]) -> object:
        rows.append(len(pieces))
        return rfft(pieces)

    monkeypatch.setattr(np.fft, "rfft", counted)
    columns(np.zeros(30000, np.float32), 12000)
    assert rows == [30, 30, 15]


def test_the_accumulator_writes_the_columns_each_second_from_its_start() -> None:
    sound = noise(2.5, 4)
    written: list[tuple[int, NDArray[np.uint8]]] = []
    accumulator = Accumulator(3.19, lambda first, found: written.append((first, found)))
    blocks = np.split(sound, len(sound) // BLOCK)
    for block in blocks[: RATE // BLOCK]:
        accumulator.add(block)
    after_one_second = [first for first, _ in written]
    for block in blocks[RATE // BLOCK :]:
        accumulator.add(block)
    accumulator.flush()
    assert after_one_second == [96]
    assert [first for first, _ in written] == [96, 125, 155]
    whole = columns(sound[480:].mean(axis=1), RATE)
    assert np.array_equal(np.concatenate([found for _, found in written]), whole)
