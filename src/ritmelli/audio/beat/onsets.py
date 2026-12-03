import numpy as np
from numpy.typing import NDArray
from scipy import ndimage, signal

from ritmelli.audio.beat.tuning import FFT_SIZE, HOP, KICK_HZ


def _spectrum(x: NDArray[np.float32]) -> NDArray[np.complex64]:
    return signal.stft(
        x,
        nperseg=int(FFT_SIZE),
        noverlap=int(FFT_SIZE - HOP),
        boundary=None,
        padded=False,
    )[2]


def _rise(magnitude: NDArray[np.float32] | NDArray[np.float64]) -> NDArray[np.float64]:
    o = np.maximum(np.diff(np.log1p(100.0 * magnitude)), 0.0).sum(axis=0)
    return np.maximum(o - np.convolve(o, np.ones(17) / 17, mode="same"), 0.0)


def onsets(
    x: NDArray[np.float32], rate: int, high_hz: float = 8000.0, low_hz: float = 0.0
) -> NDArray[np.float64]:
    low, high = int(low_hz * FFT_SIZE / rate), int(high_hz * FFT_SIZE / rate) + 1
    return _rise(np.abs(_spectrum(x)[low:high]))


def percussive_bass(x: NDArray[np.float32], rate: int) -> NDArray[np.float64]:
    top = int(KICK_HZ * FFT_SIZE / rate) + 1
    magnitude = np.abs(_spectrum(x)[: top + 8])
    kept = np.empty((top, magnitude.shape[1]))
    for a in range(0, magnitude.shape[1], 100):
        start = max(0, a - 8)
        piece = magnitude[:, start : a + 108]
        held = ndimage.median_filter(piece, size=(1, 17))[:top]
        struck = ndimage.median_filter(piece, size=(17, 1))[:top]
        percussive = piece[:top] * struck**2 / (held**2 + struck**2 + 1e-12)
        kept[:, a : a + 100] = percussive[:, a - start : a - start + 100]
    return _rise(kept)


def autocorrelation(o: NDArray[np.float64]) -> NDArray[np.float64]:
    o = o - o.mean()
    f = np.fft.rfft(o, 2 * len(o))
    ac = np.fft.irfft(f * np.conj(f))[: len(o)]
    return ac / (ac[0] + 1e-9)
