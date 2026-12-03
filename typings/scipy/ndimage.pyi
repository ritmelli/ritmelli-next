import numpy as np
from numpy.typing import NDArray

def median_filter(
    image: NDArray[np.float32], /, size: tuple[int, int]
) -> NDArray[np.float32]: ...
