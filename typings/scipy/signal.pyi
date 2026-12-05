from typing import Literal, overload

import numpy as np
from numpy.typing import NDArray

@overload
def sosfilt(
    sos: NDArray[np.float64], x: NDArray[np.float32] | NDArray[np.float64], axis: int
) -> NDArray[np.float64]: ...
@overload
def sosfilt(
    sos: NDArray[np.float64], x: NDArray[np.float64], axis: int, zi: NDArray[np.float64]
) -> tuple[NDArray[np.float64], NDArray[np.float64]]: ...
def sosfiltfilt(
    sos: NDArray[np.float64], x: NDArray[np.float32], axis: int
) -> NDArray[np.float64]: ...
def butter(
    N: int,
    Wn: float | list[float],
    btype: str = ...,
    *,
    output: Literal["sos"],
    fs: float,
) -> NDArray[np.float64]: ...
def correlate(
    in1: NDArray[np.float32], in2: NDArray[np.float32], mode: str
) -> NDArray[np.float32]: ...
def kaiser_beta(a: float) -> float: ...
def firwin(
    numtaps: int,
    cutoff: float,
    *,
    window: tuple[str, float] = ...,
    width: float = ...,
    fs: float = ...,
) -> NDArray[np.float64]: ...
def firwin2(
    numtaps: int, freq: NDArray[np.float64], gain: NDArray[np.float64]
) -> NDArray[np.float64]: ...
def minimum_phase(
    h: NDArray[np.float64], method: str, *, half: bool
) -> NDArray[np.float64]: ...
def stft(
    x: NDArray[np.float32], *, nperseg: int, noverlap: int, boundary: None, padded: bool
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.complex64]]: ...
def get_window(
    window: str | tuple[str, float], Nx: int, fftbins: bool = ...
) -> NDArray[np.float64]: ...
def resample_poly(
    x: NDArray[np.float32], up: int, down: int, *, window: NDArray[np.float64]
) -> NDArray[np.float64]: ...
