from bisect import bisect_left

import numpy as np

from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.transition.ending import BlockLevels
from ritmelli.audio.transition.tuning import LEVELS_MAX


def second(kept: Kept, block: int) -> float:
    read, bent = kept.first + block, kept.bent
    if bent is None or read < bent[0]:
        return kept.seconds + read * BLOCK / RATE
    last = min(read - bent[0], len(bent[1]) - 1)
    return bent[1][last] + (read - bent[0] - last) * BLOCK / RATE


def block_at(kept: Kept, seconds: float) -> int:
    bent = kept.bent
    if bent is None or seconds < bent[1][0]:
        return round((seconds - kept.seconds) * RATE / BLOCK) - kept.first
    near = bisect_left(bent[1], seconds - BLOCK / RATE / 2)
    if near == len(bent[1]):
        near += round((seconds - bent[1][-1]) * RATE / BLOCK) - 1
    return bent[0] + near - kept.first


def levels(kept: Kept) -> BlockLevels:
    blocks = kept.blocks
    return [
        (second(kept, block), len(audio), float(np.sqrt(np.mean(audio * audio))))
        for block in range(max(0, len(blocks) - int(LEVELS_MAX)), len(blocks))
        for audio in [blocks[block]]
    ]
