from typing import NamedTuple

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.core.splice import Splice
from ritmelli.audio.effects import Plan
from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import BLOCK, CHANNELS
from ritmelli.audio.transition.handover import Handover
from ritmelli.audio.transition.levels import block_at, second

Coming = tuple[int, NDArray[np.float32], NDArray[np.float64], int]


class Draft(NamedTuple):
    hand: Handover
    begins: int
    audio: NDArray[np.float32]
    seconds: NDArray[np.float64]
    from_block: int
    fall: int
    rise: int
    plan: Plan


def unstretched(into: Kept, entry: int, blocks: int, begins: int) -> Coming:
    audio = np.concatenate(into.blocks[entry : entry + blocks])
    ends = (second(into, entry), second(into, entry + blocks))
    return begins, audio, np.linspace(*ends, len(audio) + 1), entry + blocks


def render(
    out: Kept,
    cross: float,
    draft: Draft,
    gains: tuple[float, float],
    splice: Splice,
    generation: int,
) -> int | None:
    lead, begins, audio = draft.hand.silent_blocks, draft.begins, draft.audio
    count = (begins + len(audio)) // BLOCK
    if count > splice.capacity:
        return None
    handed = block_at(out, cross) - lead
    mix = np.zeros_like(audio, shape=(count, BLOCK, CHANNELS))
    for index, block in enumerate(out.blocks[handed : handed + draft.fall]):
        mix[index, : len(block)] = block
    frames = draft.fall * BLOCK
    fade = np.arange(frames) / frames * (np.pi / 2)
    flat = mix.reshape(count * BLOCK, CHANNELS)
    flat[:frames] *= (np.cos(fade) * gains[0])[:, None]
    rise = np.minimum((np.arange(len(audio)) + begins - lead * BLOCK) / draft.rise, 1.0)
    flat[begins:] += audio * (np.sin(rise * (np.pi / 2)) * gains[1])[:, None]
    ends = (np.arange(count) + 1) * BLOCK - begins
    seconds = np.interp(ends, np.arange(len(draft.seconds)), draft.seconds)
    for index in range(count):
        splice.write(index, mix[index], float(seconds[index]))
    splice.seal(generation, count)
    return out.first + handed
