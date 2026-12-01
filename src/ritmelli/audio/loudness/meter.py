import math

import numpy as np
from numpy.typing import NDArray
from scipy import signal

from ritmelli.audio.messages import CHANNELS, RATE
from ritmelli.audio.tuning import LOUDNESS_CEILING_DB, LOUDNESS_TARGET

K_WEIGHTING = np.array(
    [
        [
            1.53512485958697,
            -2.69169618940638,
            1.19839281085285,
            1.0,
            -1.69065929318241,
            0.73248077421585,
        ],
        [1.0, -2.0, 1.0, 1.0, -1.99004745483398, 0.99007225036621],
    ]
)
PIECE = RATE // 10
OFFSET = -0.691
GATE = 10 ** ((-70 - OFFSET) / 10)


class Loudness:
    def __init__(self) -> None:
        self._state = np.zeros((len(K_WEIGHTING), 2, CHANNELS))
        self._rest = np.zeros(0)
        self._pieces: list[float] = []
        self._frames = 0

    @property
    def seconds(self) -> float:
        return self._frames / RATE

    def hear(self, block: NDArray[np.float32]) -> None:
        if not len(block):
            return
        weighted, self._state = signal.sosfilt(
            K_WEIGHTING, block.astype(np.float64), axis=0, zi=self._state
        )
        power = np.concatenate([self._rest, np.sum(weighted * weighted, axis=1)])
        done = len(power) // PIECE * PIECE
        self._pieces.extend(power[:done].reshape(done // PIECE, PIECE).mean(axis=1))
        self._rest = power[done:]
        self._frames += len(block)

    def lufs(self) -> float | None:
        pieces = np.array(self._pieces)
        blocks = (pieces[:-3] + pieces[1:-2] + pieces[2:-1] + pieces[3:]) / 4
        heard = blocks[blocks > GATE]
        if not len(heard):
            return None
        loud = heard[heard > np.mean(heard) / 10]
        return OFFSET + 10 * math.log10(np.mean(loud))


def gain_db(lufs: float) -> float:
    return min(LOUDNESS_CEILING_DB, LOUDNESS_TARGET - lufs)
