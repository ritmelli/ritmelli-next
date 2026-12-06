from math import ceil

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.beat.grid import BeatGrid, measure, phase
from ritmelli.audio.effects import Grid, Plan
from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.stretch.stretch import stretch_head
from ritmelli.audio.transition.beats import bass_swap, last_beat, on_grid, ratio
from ritmelli.audio.transition.ending import BlockLevels, Ending
from ritmelli.audio.transition.entry import dj_entry, low_intro
from ritmelli.audio.transition.handover import Handover, handover
from ritmelli.audio.transition.hit import cut, last_hit
from ritmelli.audio.transition.levels import block_at, second
from ritmelli.audio.transition.render import Coming, Draft, eased
from ritmelli.audio.transition.tuning import (
    COMB_MIN,
    CUT_LEAD_MAX_S,
    DJ_IN_LEVEL,
    DJ_OUT_BEATS,
    EARLY_BEAT_S,
    GRID_MIN_S,
    GRID_S,
    HARD_FADE_IN_S,
    HARD_FADE_OUT_S,
    HARD_OVERLAP_S,
    HELD_BEATS,
    PHASE_BEFORE_S,
    PHASE_S,
    TEMPO_MAX,
    USUAL_BEATS,
)

Measured = tuple[tuple[float, BeatGrid], tuple[float, BeatGrid]]


def excerpt(kept: Kept, start: float, end: float) -> tuple[float, NDArray[np.float32]]:
    first = max(0, block_at(kept, start))
    return second(kept, first), np.concatenate(kept.blocks[first : block_at(kept, end)])


def long_grid(kept: Kept, start: float, end: float) -> tuple[float, BeatGrid] | None:
    at, x = excerpt(kept, start, end)
    return (at, measure(x, RATE)) if len(x) >= GRID_MIN_S * RATE else None


def measured(out: Kept, into: Kept, last: float, start: float) -> Measured | str:
    going = long_grid(out, last - GRID_S, last)
    if going is None:
        return "short_end"
    coming = long_grid(into, start, start + GRID_S)
    if coming is None:
        return "short_start"
    return (going, coming) if going[1].firm else "unsteady_end"


def placed(
    kept: Kept, start: float, end: float, period: float, near: float
) -> float | None:
    at, x = excerpt(kept, start, end)
    found, score = phase(x, RATE, period, (near - at) % period)
    return at + found if score >= COMB_MIN else None


def first_beat(into: Kept, start: float, at: float, beats: BeatGrid) -> float | None:
    if not beats.firm:
        return 0.0
    found = placed(into, start, start + PHASE_S, beats.period, at + beats.phase)
    if found is None:
        return None
    return (found - start + EARLY_BEAT_S) % beats.period - EARLY_BEAT_S


def head(
    into: Kept, start: float, speed: float, held: int, hand: Handover, blocks: int
) -> tuple[Coming, tuple[float, float, float, float]] | None:
    entry, lead = block_at(into, start), hand.silent_blocks * BLOCK
    if not held:
        begins = lead + hand.silent_frames
        return eased(into, entry, blocks, begins), (speed, 0.0, 0.0, 0.0)
    stretched = stretch_head(into.blocks, entry, speed, held, hand.silent_frames)
    if stretched is None:
        return None
    moved = second(into, entry) + stretched.positions / RATE
    seconds = np.append(moved, second(into, stretched.from_block))
    went = stretched.positions[held + 1] - stretched.positions[held]
    shape = (speed, held / RATE, stretched.ramp / RATE, went - 1)
    begins = lead + hand.silent_frames
    return (begins, stretched.audio, seconds, stretched.from_block), shape


def on_beat(
    out: Kept,
    into: Kept,
    end: Ending,
    start: float,
    starts: NDArray[np.float64],
    in_levels: BlockLevels,
) -> Draft | str:
    found = measured(out, into, end.end, start)
    if isinstance(found, str):
        return found
    (out_at, out_grid), coming = found
    period, in_grid = out_grid.period, coming[1]
    if in_grid.firm and low_intro(in_levels, start, period):
        return dj(out, into, end, start, starts, found, in_levels)
    beat = placed(out, end.end - PHASE_S, end.end, period, out_at + out_grid.phase)
    if beat is None:
        return "no_phase"
    first = first_beat(into, start, *coming)
    speed = ratio(period, in_grid.period)
    if first is not None and in_grid.firm and abs(speed - 1) <= TEMPO_MAX:
        held = int((in_grid.period / speed + HELD_BEATS * period) * RATE)
        drafted = landed(
            out, into, end, start, starts, found, (beat, first), (speed, held)
        )
        if isinstance(drafted, Draft):
            return drafted
    return landed(out, into, end, start, starts, found, (beat, first or 0.0), (1.0, 0))


def landed(
    out: Kept,
    into: Kept,
    end: Ending,
    start: float,
    starts: NDArray[np.float64],
    sides: Measured,
    beats: tuple[float, float],
    shape: tuple[float, int],
) -> Draft | str:
    (out_at, out_grid), (_, in_grid) = sides
    (beat, first), (speed, held), period = beats, shape, out_grid.period
    lead = first / speed
    after = beat + last_beat(beat, period, lead, end.end, end.low) * period
    heard = excerpt(out, after - USUAL_BEATS * period, after)
    found = last_hit(heard, after, period, end.drop) if lead <= CUT_LEAD_MAX_S else None
    hit = after if found is None else found
    at, file_end = hit - lead, second(out, len(out.blocks))
    hand = handover(starts, file_end, at)
    fall = round(min(max(end.end - at, HARD_OVERLAP_S), HARD_FADE_OUT_S) * RATE / BLOCK)
    fall, hold, echo = fall * BLOCK, 0, None
    if found is not None:
        played = in_grid.period / speed
        hand, fall, hold, echo = cut(heard, starts, file_end, at, found, played)
    blocks = ceil((fall if echo is None else len(echo)) / BLOCK)
    shaped = head(into, start, speed, held, hand, blocks)
    if shaped is None:
        return "short_start"
    rise = hand.silent_frames + int(HARD_FADE_IN_S * RATE)
    fades = (fall / RATE, rise / RATE, hold / RATE, 1.0, rise / RATE)
    grid_out = Grid(out_grid.bpm, period, beat, out_at, max(end.end, after))
    grid_in = Grid(in_grid.bpm, in_grid.period, start + first, start, start + GRID_S)
    grids = (grid_out, grid_in if in_grid.firm else None)
    plan = Plan(True, at, start, at, *shaped[1], *fades, None, *grids, None)
    return Draft(hand, *shaped[0], fall, rise, plan, echo)


def on_fade(
    out: Kept,
    into: Kept,
    end: Ending,
    start: float,
    starts: NDArray[np.float64],
    in_levels: BlockLevels,
) -> Draft | str:
    found = measured(out, into, end.low, start)
    if isinstance(found, str):
        return found
    return dj(out, into, end, start, starts, found, in_levels)


def dj(
    out: Kept,
    into: Kept,
    end: Ending,
    start: float,
    starts: NDArray[np.float64],
    found: Measured,
    in_levels: BlockLevels,
) -> Draft | str:
    (out_at, out_grid), (in_at, in_grid) = found
    if not in_grid.firm:
        return "unsteady_start"
    period = out_grid.period
    speed = ratio(period, in_grid.period)
    if abs(speed - 1) > TEMPO_MAX:
        return "far_tempos"
    near = in_at + in_grid.phase
    beats, begins, _ = dj_entry(in_levels, start, period, in_grid.period, speed, near)
    begins = second(into, block_at(into, begins))
    turn = end.drop - beats * period
    if block_at(out, turn - PHASE_BEFORE_S) < 0:
        return "short_end"
    beat = placed(out, turn - PHASE_BEFORE_S, end.drop, period, out_at + out_grid.phase)
    first = first_beat(into, begins, in_at, in_grid)
    if beat is None or first is None:
        return "no_phase"
    at = on_grid(beat, period, turn, first / speed)
    hand = handover(starts, second(out, len(out.blocks)), at)
    _, since, full = bass_swap(beat, period, end.drop, at, hand.silent_frames, RATE)
    fading = DJ_OUT_BEATS * period * RATE
    fall = round((since + fading) / BLOCK)
    shaped = head(into, begins, speed, int(beats * period * RATE + fading), hand, fall)
    if shaped is None:
        return "short_start"
    fades = (fall * BLOCK / RATE, since / RATE, since / RATE, DJ_IN_LEVEL, full / RATE)
    grid_out = Grid(out_grid.bpm, period, beat, out_at, end.low)
    grid_in = Grid(in_grid.bpm, in_grid.period, begins + first, begins, begins + GRID_S)
    bass = (since / RATE, full / RATE)
    plan = Plan(True, at, begins, at, *shaped[1], *fades, bass, grid_out, grid_in, None)
    return Draft(hand, *shaped[0], fall * BLOCK, since, plan)
