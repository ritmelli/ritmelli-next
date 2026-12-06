import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.messages import BLOCK, CHANNELS


class Splice:
    def __init__(self, capacity: int) -> None:
        self.capacity = capacity
        self.seconds = 0.0
        self.gains = np.ones(2)
        self._blocks = np.zeros((capacity, BLOCK, CHANNELS), np.float32)
        self._outgoing = np.zeros_like(self._blocks)
        self.outgoing = self._outgoing
        self._seconds = np.zeros(capacity)
        self._sealed: tuple[int, int] | None = None
        self._unplayed = iter(range(0))

    def write(self, index: int, block: NDArray[np.float32], seconds: float) -> None:
        frames = len(block)
        self._blocks[index, :frames] = block
        self._blocks[index, frames:] = 0.0
        self._seconds[index] = seconds

    def write_outgoing(
        self, blocks: NDArray[np.float32], gains: tuple[float, float]
    ) -> None:
        self._outgoing[: len(blocks)] = blocks
        self.gains[:] = gains

    def seal(self, generation: int, count: int) -> None:
        self._sealed = (generation, count)

    def start(self, generation: int) -> bool:
        sealed = self._sealed
        if sealed is None or sealed[0] != generation:
            return False
        self._unplayed = iter(range(sealed[1]))
        self.seconds = float(self._seconds[0])
        return True

    def take(self) -> NDArray[np.float32] | None:
        index = next(self._unplayed, None)
        if index is None:
            return None
        self.seconds = float(self._seconds[index])
        self.outgoing = self._outgoing[index]
        return self._blocks[index]

    def stop(self) -> None:
        self._unplayed = iter(range(0))
