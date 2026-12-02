import math
from collections.abc import Callable
from itertools import pairwise

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.tuning import (
    WAVE_FLOOR_DB,
    WAVE_HIGH_HZ,
    WAVE_LOW_HZ,
    WAVE_MID_HZ,
    WAVE_STEP_S,
    WAVE_TOP_HZ,
)

type Done = Callable[[NDArray[np.uint8] | None, str], None]


def columns(sound: NDArray[np.float32], rate: int) -> NDArray[np.uint8]:
    size = round(rate * WAVE_STEP_S)
    count = len(sound) // size
    window = np.hanning(size).astype(np.float32)
    hz = np.fft.rfftfreq(size, 1 / rate)
    edges = pairwise((WAVE_LOW_HZ, WAVE_MID_HZ, WAVE_HIGH_HZ, WAVE_TOP_HZ))
    bands = [(hz >= low) & (hz < high) for low, high in edges]
    scale = 2 / (size * (window * window).sum())
    second = round(1 / WAVE_STEP_S)
    found = np.zeros((count, len(bands)), np.uint8)
    for start in range(0, count, second):
        piece = sound[start * size : min(count, start + second) * size]
        rows = piece.reshape(len(piece) // size, size)
        power = np.abs(np.fft.rfft(rows * window)) ** 2
        for band, inside in enumerate(bands):
            db = 10 * np.log10(power[:, inside].sum(axis=1) * scale + 1e-12)
            byte = (db - WAVE_FLOOR_DB) / -WAVE_FLOOR_DB * 255
            found[start : start + len(power), band] = np.clip(byte, 0, 255)
    return found


class Accumulator:
    def __init__(
        self, seconds: float, rate: int, write: Callable[[int, NDArray[np.uint8]], None]
    ) -> None:
        self._start = seconds
        self._rate = rate
        self._write = write
        self._pending = [np.array([], np.float32)]

    def add(self, block: NDArray[np.float32]) -> None:
        self._pending.append(block.mean(axis=1))
        if sum(map(len, self._pending)) >= self._rate:
            self.flush()

    def flush(self) -> None:
        sound = np.concatenate(self._pending)
        size = round(self._rate * WAVE_STEP_S)
        first = math.ceil(self._start / WAVE_STEP_S - 1e-6)
        skip = round((first * WAVE_STEP_S - self._start) * self._rate)
        count = max(0, (len(sound) - skip) // size)
        if count:
            self._write(first, columns(sound[skip : skip + count * size], self._rate))
        self._pending = [sound[skip + count * size :]]
        self._start = (first + count) * WAVE_STEP_S
