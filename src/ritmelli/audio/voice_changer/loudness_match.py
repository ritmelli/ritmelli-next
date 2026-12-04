import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.voice_changer.tuning import (
    BATCH,
    FALL_DB,
    MATCH_SMOOTHING,
    MEAN_BLOCKS,
    RISE_DB,
    SEAM_S,
)

PEAK_CEILING = 0.89
QUIET_POWER = 10**-5.5


class LoudnessMatch:
    def __init__(self) -> None:
        self._raw = np.zeros(int(BATCH + SEAM_S * RATE))
        self._db = 0.0
        self._raw_power = self._converted_power = 1e-10

    def hear(self, raw: NDArray[np.float32]) -> None:
        self._raw[: -len(raw)] = self._raw[len(raw) :]
        self._raw[-len(raw) :] = raw

    def gain(self, converted: NDArray[np.float32]) -> NDArray[np.float32]:
        count = len(converted) // BLOCK
        out = converted.reshape(count, BLOCK)
        raw = self._raw[: len(converted)].reshape(count, BLOCK)
        raw_power = (raw * raw).mean(axis=1)
        converted_power = (out * out).mean(axis=1)
        ceilings = 20 * np.log10(PEAK_CEILING / (np.abs(out).max(axis=1) + 1e-9))
        db = [self._db]
        for i in range(count):
            heard = float(raw_power[i]), float(converted_power[i]), float(ceilings[i])
            db.append(self._next_db(*heard))
        centers = np.arange(-1, count) * BLOCK + BLOCK / 2
        curve = np.interp(np.arange(len(converted)), centers, db)
        return (10 ** (curve / 20)).astype(np.float32)

    def _next_db(
        self, raw_power: float, converted_power: float, ceiling: float
    ) -> float:
        self._raw_power += (raw_power - self._raw_power) / MEAN_BLOCKS
        self._converted_power += (converted_power - self._converted_power) / MEAN_BLOCKS
        ratio = 10 * np.log10(self._raw_power / self._converted_power)
        wanted = float(np.clip(ratio, -FALL_DB, RISE_DB))
        if converted_power < QUIET_POWER:
            wanted = min(wanted, 0.0)
        if wanted > ceiling:
            glided = self._db + (ceiling - self._db) * MATCH_SMOOTHING
            self._db = min(glided, ceiling)
        else:
            self._db += (wanted - self._db) * MATCH_SMOOTHING
        return self._db
