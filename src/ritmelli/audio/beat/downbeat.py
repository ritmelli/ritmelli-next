from collections.abc import Callable, Mapping
from math import gcd, log
from typing import Any

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from numpy.typing import NDArray
from scipy import ndimage, signal

from ritmelli.audio.beat.tuning import MODEL_FRAMES_PER_S

Run = Callable[[Mapping[str, NDArray[Any]]], list[NDArray[Any]]]
Times = NDArray[np.float64]

MODEL_RATE = 22050
MODEL_HOP = MODEL_RATE // int(MODEL_FRAMES_PER_S)
MODEL_FFT_SIZE = 1024
MEL_BANDS = 128
LOWEST_HZ = 30.0
HIGHEST_HZ = 11000.0
KNEE_HZ = 1000.0
KNEE_MEL = 15.0
HZ_PER_MEL = KNEE_HZ / KNEE_MEL
LOG_STEP = log(6.4) / 27
LOW_PASS_WIDTH_HZ = 700.0
CHUNK = 1500
EDGE = 6


def _hz(mel: NDArray[np.float64]) -> NDArray[np.float64]:
    above = KNEE_HZ * np.exp(LOG_STEP * (mel - KNEE_MEL))
    return np.where(mel >= KNEE_MEL, above, mel * HZ_PER_MEL)


def _mel_bank() -> NDArray[np.float32]:
    bins = np.linspace(0, MODEL_RATE // 2, MODEL_FFT_SIZE // 2 + 1)
    highest = KNEE_MEL + log(HIGHEST_HZ / KNEE_HZ) / LOG_STEP
    points = _hz(np.linspace(LOWEST_HZ / HZ_PER_MEL, highest, MEL_BANDS + 2))
    widths = np.diff(points)
    ramp = points[None, :] - bins[:, None]
    lower = -ramp[:, :-2] / widths[:-1]
    upper = ramp[:, 2:] / widths[1:]
    return np.maximum(0.0, np.minimum(lower, upper)).astype(np.float32)


BANK = _mel_bank()


def _low_pass(rate: int) -> tuple[int, int, NDArray[np.float64]]:
    common = gcd(rate, MODEL_RATE)
    up, down = MODEL_RATE // common, rate // common
    fs = rate * up
    taps = int(6.6 * fs / LOW_PASS_WIDTH_HZ) | 1
    return up, down, signal.firwin(taps, 10550.0, width=LOW_PASS_WIDTH_HZ, fs=fs)


def spectrogram(x: NDArray[np.float32], rate: int) -> NDArray[np.float32]:
    up, down, low_pass = _low_pass(rate)
    y = signal.resample_poly(x, up, down, window=low_pass)
    y = np.pad(y, MODEL_FFT_SIZE // 2, mode="reflect")
    window = signal.get_window("hann", MODEL_FFT_SIZE)
    frames = sliding_window_view(y, MODEL_FFT_SIZE)[::MODEL_HOP] * window
    magnitude = np.abs(np.fft.rfft(frames)) / np.sqrt(MODEL_FFT_SIZE)
    return np.log1p(1000.0 * (magnitude @ BANK)).astype(np.float32)


def _peaks(logits: NDArray[np.float64]) -> NDArray[np.float64]:
    top = (logits == ndimage.maximum_filter1d(logits, 7)) & (logits > 0)
    groups, count = ndimage.label(top)
    return ndimage.mean(np.arange(len(logits)), groups, np.arange(1, count + 1))


class Downbeat:
    def __init__(self, run: Run) -> None:
        self._run = run

    def logits(
        self, spect: NDArray[np.float32]
    ) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
        n = len(spect)
        starts = np.arange(-EDGE, n - EDGE, CHUNK - 2 * EDGE)
        starts[-1] = max(-EDGE, n - (CHUNK - EDGE))
        beat = np.zeros(n)
        downbeat = np.zeros(n)
        for start in starts[::-1]:
            chunk = spect[max(start, 0) : start + CHUNK]
            after = max(0, min(EDGE, start + CHUNK - n))
            chunk = np.pad(chunk, ((max(0, -start), after), (0, 0)))
            ran = self._run({"spect": chunk[None]})
            b, d = ran[0][0][EDGE:-EDGE], ran[1][0][EDGE:-EDGE]
            first = start + EDGE
            m = min(len(b), n - first)
            beat[first : first + m] = b[:m]
            downbeat[first : first + m] = d[:m]
        return beat, downbeat

    def beats(self, x: NDArray[np.float32], rate: int) -> tuple[Times, Times]:
        beat, downbeat = self.logits(spectrogram(x, rate))
        beats = _peaks(beat) / MODEL_FRAMES_PER_S
        downbeats = _peaks(downbeat) / MODEL_FRAMES_PER_S
        if len(beats):
            nearest = np.abs(beats[None, :] - downbeats[:, None]).argmin(axis=1)
            downbeats = np.unique(beats[nearest])
        return beats, downbeats
