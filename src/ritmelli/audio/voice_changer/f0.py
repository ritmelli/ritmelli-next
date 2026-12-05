from typing import NamedTuple

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from numpy.typing import NDArray

from ritmelli.audio.voice_changer.tuning import PITCH_FLOOR


class MelSettings(NamedTuple):
    n_fft: int
    hop: int
    floor: float


class Mel:
    def __init__(
        self,
        settings: MelSettings,
        window: NDArray[np.float32],
        base: NDArray[np.float32],
    ) -> None:
        self._settings = settings
        self._window = window
        self._base = base.T

    def __call__(self, samples: NDArray[np.float32]) -> NDArray[np.float32]:
        n_fft, hop = self._settings.n_fft, self._settings.hop
        padded = np.pad(samples, (n_fft - hop) // 2, mode="reflect")
        frames = sliding_window_view(padded, n_fft)[::hop]
        magnitude = np.sqrt(np.abs(np.fft.rfft(frames * self._window)) ** 2 + 1e-9)
        mel = np.log(np.maximum(magnitude @ self._base, self._settings.floor))
        return np.concatenate([mel, mel[-1:]])[None]


def f0_of(
    output: NDArray[np.float32], cents: NDArray[np.float32]
) -> tuple[NDArray[np.float32], NDArray[np.float32]]:
    peak = output.argmax(axis=1)
    bins = np.clip(np.arange(9) + peak[:, None] - 4, 0, output.shape[1] - 1)
    near = np.take_along_axis(output, bins, axis=1)
    total = near.sum(axis=1)
    cent = (cents[bins] * near).sum(axis=1) / np.maximum(
        total, np.finfo(np.float32).tiny
    )
    confidence = output.max(axis=1)
    hz = np.where(confidence <= float(PITCH_FLOOR), 0.0, 10.0 * 2 ** (cent / 1200.0))
    return hz, confidence


def coarse(f0: NDArray[np.float32]) -> NDArray[np.int64]:
    mel = 1127.0 * np.log(1.0 + f0 / 700.0)
    note = (mel - 50.0) * 254 / (1100.0 - 50.0) + 1
    return np.round(np.clip(note, 1, 255)).astype(np.int64)
