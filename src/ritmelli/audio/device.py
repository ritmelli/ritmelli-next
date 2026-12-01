from typing import Protocol

import numpy as np
from numpy.typing import NDArray


class Device(Protocol):
    def headphones(self, block: NDArray[np.float32]) -> None: ...


class Memory:
    def __init__(self) -> None:
        self.blocks: list[NDArray[np.float32]] = []

    def headphones(self, block: NDArray[np.float32]) -> None:
        self.blocks.append(block.copy())


class Nothing:
    def headphones(self, block: NDArray[np.float32]) -> None:
        pass
