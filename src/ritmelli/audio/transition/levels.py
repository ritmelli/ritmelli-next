import numpy as np

from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.transition.ending import BlockLevels
from ritmelli.audio.transition.tuning import LEVELS_MAX


def second(kept: Kept, block: int) -> float:
    return kept.seconds + (kept.first + block) * BLOCK / RATE


def block_at(kept: Kept, seconds: float) -> int:
    return round((seconds - kept.seconds) * RATE / BLOCK) - kept.first


def levels(kept: Kept) -> BlockLevels:
    blocks = kept.blocks
    return [
        (second(kept, block), len(audio), float(np.sqrt(np.mean(audio * audio))))
        for block in range(max(0, len(blocks) - int(LEVELS_MAX)), len(blocks))
        for audio in [blocks[block]]
    ]
