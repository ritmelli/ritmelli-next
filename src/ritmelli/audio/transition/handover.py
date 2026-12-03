from typing import NamedTuple

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.transition.tuning import HEADROOM_S


class Handover(NamedTuple):
    cross: float | None
    silent_blocks: int
    silent_frames: int


def handover(starts: NDArray[np.float64], file_end: float, t0: float) -> Handover:
    if t0 < starts[0] + HEADROOM_S:
        return Handover(None, 0, 0)
    if t0 >= file_end:
        blocks = int((t0 - file_end) * RATE // BLOCK)
        cross = file_end + blocks * BLOCK / RATE
        return Handover(cross, blocks, round((t0 - cross) * RATE))
    cross = float(starts[np.searchsorted(starts, t0, side="right") - 1])
    return Handover(cross, 0, round((t0 - cross) * RATE))
