import numpy as np

from ritmelli.audio.core.splice import Splice
from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import BLOCK, CHANNELS, RATE
from ritmelli.audio.transition.levels import block_at, second


def render(
    out: Kept,
    cross: float,
    lead: int,
    into: Kept,
    entry: int,
    overlap: int,
    gains: tuple[float, float],
    splice: Splice,
    generation: int,
) -> int | None:
    count = lead + overlap
    if count > splice.capacity or len(into.blocks) <= entry + overlap:
        return None
    handed = block_at(out, cross) - lead
    coming = np.concatenate(into.blocks[entry : entry + overlap])
    mix = np.zeros_like(coming, shape=(count, BLOCK, CHANNELS))
    for index, block in enumerate(out.blocks[handed : handed + overlap]):
        mix[index, : len(block)] = block
    frames = overlap * BLOCK
    fade = np.arange(frames) / frames * (np.pi / 2)
    flat = mix.reshape(count * BLOCK, CHANNELS)
    flat[:frames] *= (np.cos(fade) * gains[0])[:, None]
    flat[lead * BLOCK :] += coming * (np.sin(fade) * gains[1])[:, None]
    seconds = second(into, entry + overlap)
    for index in range(count):
        splice.write(index, mix[index], seconds + (index + 1 - count) * BLOCK / RATE)
    splice.seal(generation, count)
    return out.first + handed
