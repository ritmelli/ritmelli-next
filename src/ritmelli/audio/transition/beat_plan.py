import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.beat.grid import BeatGrid, measure, phase
from ritmelli.audio.effects import Grid, Plan
from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.stretch.stretch import stretch_head
from ritmelli.audio.transition.beats import last_beat, ratio
from ritmelli.audio.transition.ending import Ending
from ritmelli.audio.transition.handover import Handover, handover
from ritmelli.audio.transition.levels import block_at, second
from ritmelli.audio.transition.render import Coming, Draft, unstretched
from ritmelli.audio.transition.tuning import (
    COMB_MIN,
    EARLY_BEAT_S,
    GRID_MIN_S,
    GRID_S,
    HARD_FADE_IN_S,
    HARD_FADE_OUT_S,
    HARD_OVERLAP_S,
    HELD_BEATS,
    PHASE_S,
    TEMPO_MAX,
)


def excerpt(kept: Kept, start: float, end: float) -> tuple[float, NDArray[np.float32]]:
    first = max(0, block_at(kept, start))
    return second(kept, first), np.concatenate(kept.blocks[first : block_at(kept, end)])


def long_grid(kept: Kept, start: float, end: float) -> tuple[float, BeatGrid] | None:
    at, x = excerpt(kept, start, end)
    return (at, measure(x, RATE)) if len(x) >= GRID_MIN_S * RATE else None


def placed(kept: Kept, start: float, period: float, near: float) -> float | None:
    at, x = excerpt(kept, start, start + PHASE_S)
    found, score = phase(x, RATE, period, (near - at) % period)
    return at + found if score >= COMB_MIN else None


def first_beat(
    into: Kept, start: float, coming: tuple[float, BeatGrid]
) -> float | None:
    at, beats = coming
    if not beats.firm:
        return 0.0
    found = placed(into, start, beats.period, at + beats.phase)
    if found is None:
        return None
    return (found - start + EARLY_BEAT_S) % beats.period - EARLY_BEAT_S


def head(
    into: Kept, start: float, speed: float, held: int, hand: Handover, fall: int
) -> tuple[Coming, tuple[float, float, float, float]] | None:
    entry, lead = block_at(into, start), hand.silent_blocks * BLOCK
    if not held:
        pad = round(hand.silent_frames / BLOCK) * BLOCK
        return unstretched(into, entry, fall, lead + pad), (speed, 0.0, 0.0, 0.0)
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
    out: Kept, into: Kept, end: Ending, start: float, starts: NDArray[np.float64]
) -> Draft | str:
    going = long_grid(out, end.end - GRID_S, end.end)
    if going is None:
        return "short_end"
    coming = long_grid(into, start, start + GRID_S)
    if coming is None:
        return "short_start"
    (out_at, out_grid), (_, in_grid) = going, coming
    if not out_grid.firm:
        return "unsteady_end"
    period = out_grid.period
    beat = placed(out, end.end - PHASE_S, period, out_at + out_grid.phase)
    first = first_beat(into, start, coming)
    if beat is None or first is None:
        return "no_phase"
    speed = ratio(period, in_grid.period) if in_grid.firm else 1.0
    if abs(speed - 1) > TEMPO_MAX:
        return "far_tempos"
    hit = beat + last_beat(beat, period, first / speed, end.end, end.low) * period
    at = hit - first / speed
    hand = handover(starts, second(out, len(out.blocks)), at)
    fall = round(min(max(end.end - at, HARD_OVERLAP_S), HARD_FADE_OUT_S) * RATE / BLOCK)
    beats = in_grid.period / speed + HELD_BEATS * period
    held = int(beats * RATE) if in_grid.firm else 0
    shaped = head(into, start, speed, held, hand, fall)
    if shaped is None:
        return "short_start"
    rise = hand.silent_frames + int(HARD_FADE_IN_S * RATE)
    fades = (fall * BLOCK / RATE, rise / RATE, 0.0, 1.0, rise / RATE)
    grid_out = Grid(out_grid.bpm, period, beat, out_at, max(end.end, hit))
    grid_in = Grid(in_grid.bpm, in_grid.period, start + first, start, start + GRID_S)
    grids = (grid_out, grid_in if in_grid.firm else None)
    plan = Plan(True, at, start, at, *shaped[1], *fades, None, *grids, None)
    return Draft(hand, *shaped[0], fall, rise, plan)
