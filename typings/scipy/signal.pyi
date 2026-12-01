from typing import overload

import numpy as np
from numpy.typing import NDArray

@overload
def sosfilt(
    sos: NDArray[np.float64], x: NDArray[np.float64], axis: int
) -> NDArray[np.float64]: ...
@overload
def sosfilt(
    sos: NDArray[np.float64], x: NDArray[np.float64], axis: int, zi: NDArray[np.float64]
) -> tuple[NDArray[np.float64], NDArray[np.float64]]: ...
