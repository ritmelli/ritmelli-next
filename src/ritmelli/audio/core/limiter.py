import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from numpy.typing import NDArray

from ritmelli.audio.messages import BLOCK, CHANNELS, RATE

NO_CUT = 1.0


class Limiter:
    def __init__(self, ahead: int, release_s: float) -> None:
        self._ahead = ahead
        self._held = np.zeros((ahead + BLOCK, CHANNELS), np.float32)
        self._asks = np.ones(ahead + BLOCK)
        self._least = np.ones(ahead + BLOCK)
        self._gain = np.ones(BLOCK + 1)
        self._floor = np.ones(BLOCK + 1)
        self._release = np.arange(1, BLOCK + 1) * (0.5 / (release_s * RATE))
        self._size = np.zeros((BLOCK, CHANNELS), np.float32)
        self._peak = np.zeros(BLOCK, np.float32)
        self._ceiling = np.zeros(BLOCK, np.float32)
        self._ask_windows = sliding_window_view(self._asks, ahead + 1)
        self._least_windows = sliding_window_view(self._least, ahead + 1)
        self._column = self._gain[1:, None]

    def clear(self) -> None:
        self._held.fill(0.0)
        self._asks.fill(NO_CUT)
        self._least.fill(NO_CUT)
        self._gain.fill(NO_CUT)

    def limit(self, music: NDArray[np.float32], raw: NDArray[np.float32]) -> None:
        held, asks, ahead = self._held, self._asks, self._ahead
        held[ahead:] = music
        np.abs(music, out=self._size)
        np.max(self._size, axis=1, out=self._peak)
        np.abs(raw, out=self._size)
        np.max(self._size, axis=1, out=self._ceiling)
        np.maximum(self._ceiling, 1.0, out=self._ceiling)
        np.maximum(self._peak, self._ceiling, out=self._peak)
        np.divide(self._ceiling, self._peak, out=asks[ahead:])
        if min(self._gain[0], asks.min(), self._least[:ahead].min()) == NO_CUT:
            music[:] = held[:BLOCK]
        else:
            self._cut(music)
        held[:ahead] = held[BLOCK:]

    def _cut(self, music: NDArray[np.float32]) -> None:
        ahead, asks, least, gain = self._ahead, self._asks, self._least, self._gain
        np.min(self._ask_windows, axis=1, out=least[ahead:])
        np.mean(self._least_windows, axis=1, out=gain[1:])
        np.subtract(gain[1:], self._release, out=gain[1:])
        np.minimum.accumulate(gain, out=self._floor)
        np.add(self._floor[1:], self._release, out=gain[1:])
        np.multiply(self._held[:BLOCK], self._column, out=music)
        gain[0] = gain[BLOCK]
        asks[:ahead] = asks[BLOCK:]
        least[:ahead] = least[BLOCK:]
