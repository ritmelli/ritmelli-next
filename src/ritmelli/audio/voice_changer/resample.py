from math import ceil, gcd

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from numpy.typing import NDArray


class Resampler:
    def __init__(
        self, kernel: NDArray[np.float32], source: int, target: int, width: int
    ) -> None:
        common = gcd(source, target)
        self._source = source // common
        self._target = target // common
        self._width = width
        self._kernel = kernel[:, 0, :].T

    def __call__(self, samples: NDArray[np.float32]) -> NDArray[np.float32]:
        padded = np.pad(samples, (self._width, self._width + self._source))
        windows = sliding_window_view(padded, len(self._kernel))[:: self._source]
        size = ceil(self._target * len(samples) / self._source)
        return (windows @ self._kernel).ravel()[:size]
