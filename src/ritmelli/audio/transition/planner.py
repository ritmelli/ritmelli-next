from dataclasses import replace
from typing import NamedTuple

import numpy as np

from ritmelli.audio.core.splice import Splice
from ritmelli.audio.effects import Plan
from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.transition.choice import choice
from ritmelli.audio.transition.ending import beginning, ending
from ritmelli.audio.transition.handover import handover
from ritmelli.audio.transition.levels import block_at, levels, second
from ritmelli.audio.transition.render import render
from ritmelli.audio.transition.tuning import HEADROOM_S

VOLUME = Plan(
    False,
    0.0,
    0.0,
    0.0,
    1.0,
    0.0,
    0.0,
    0.0,
    0.0,
    0.0,
    0.0,
    1.0,
    0.0,
    None,
    None,
    None,
    None,
)


class Planned(NamedTuple):
    at_block: int
    latest_block: int
    in_from_block: int
    in_seconds: float
    in_db: float
    plan: Plan


def plan(
    out: Kept, out_db: float, into: Kept, in_db: float, splice: Splice, generation: int
) -> Planned | Plan:
    end = ending(levels(out))
    if end is None:
        return replace(VOLUME, reason="no_end")
    chosen = choice(end, second(out, 0))
    starts = np.array([second(out, block) for block in range(len(out.blocks))])
    hand = handover(starts, second(out, len(out.blocks)), chosen.cross)
    if hand.cross is None:
        return replace(VOLUME, reason="short_end")
    start = beginning(levels(into))
    entry = block_at(into, start)
    overlap = round(chosen.overlap * RATE / BLOCK)
    gains = (10 ** (out_db / 20), 10 ** (in_db / 20))
    at_block = render(
        out,
        hand.cross,
        hand.silent_blocks,
        into,
        entry,
        overlap,
        gains,
        splice,
        generation,
    )
    if at_block is None:
        return replace(VOLUME, reason="short_start")
    volume = replace(
        VOLUME,
        at=hand.cross,
        start=start,
        cross=hand.cross,
        fade_out=chosen.overlap,
        fade_in=chosen.overlap,
        full_at=chosen.overlap,
    )
    latest = at_block - round(HEADROOM_S * RATE / BLOCK)
    resumed = entry + overlap
    return Planned(at_block, latest, resumed, second(into, resumed), in_db, volume)
