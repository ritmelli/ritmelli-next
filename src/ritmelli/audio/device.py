from collections import deque
from typing import Protocol

import numpy as np
from numpy.typing import NDArray


class Device(Protocol):
    def headphones(self, block: NDArray[np.float32]) -> None: ...

    def voice(self) -> NDArray[np.float32] | None: ...


class Memory:
    def __init__(self) -> None:
        self.blocks: list[NDArray[np.float32]] = []
        self.voices: deque[NDArray[np.float32]] = deque()

    def headphones(self, block: NDArray[np.float32]) -> None:
        self.blocks.append(block.copy())

    def voice(self) -> NDArray[np.float32] | None:
        return self.voices.popleft() if self.voices else None


class Nothing:
    def headphones(self, block: NDArray[np.float32]) -> None:
        pass

    def voice(self) -> None:
        pass
