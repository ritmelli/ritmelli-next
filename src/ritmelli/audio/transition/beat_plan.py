from math import ceil

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.beat.downbeat import Downbeat
from ritmelli.audio.beat.grid import BeatGrid, measure, phase
from ritmelli.audio.beat.model_grid import model_grid, model_phase
from ritmelli.audio.effects import Grid, Plan
from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.stretch.stretch import Stretched, stretch_head
from ritmelli.audio.transition.beats import bass_swap, last_beat, on_grid, ratio
from ritmelli.audio.transition.ending import BlockLevels, Ending
from ritmelli.audio.transition.entry import dj_entry, low_intro
from ritmelli.audio.transition.handover import Handover, handover
from ritmelli.audio.transition.hit import cut, last_hit, played_beat
from ritmelli.audio.transition.levels import block_at, second
from ritmelli.audio.transition.render import Coming, Draft, unstretched
from ritmelli.audio.transition.tuning import (
    COMB_MIN,
    CUT_LEAD_MAX_S,
    DJ_IN_LEVEL,
    DJ_OUT_BEATS,
    EARLY_BEAT_S,
    ECHO_HEARD_S,
    GRID_MIN_S,
    GRID_S,
    HARD_FADE_IN_S,
    HARD_FADE_OUT_S,
    HARD_OVERLAP_S,
    HELD_BEATS,
    PHASE_BEFORE_S,
    PHASE_IN_S,
    PHASE_MIN_S,
    PHASE_RAMP_S,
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


def firmed(
    kept: Kept, found: tuple[float, BeatGrid], end: float, downbeat: Downbeat | None
) -> tuple[float, BeatGrid]:
    if found[1].firm or downbeat is None:
        return found
    at, x = excerpt(kept, end - GRID_S, end)
    grid = model_grid(downbeat, x, RATE) if len(x) >= GRID_MIN_S * RATE else None
    return found if grid is None else (at, grid)


def measured(
    out: Kept,
    into: Kept,
    last: float,
    before: float,
    start: float,
    downbeat: Downbeat | None,
) -> Measured | str:
    going = long_grid(out, last - GRID_S, last)
    if going is None:
        return "short_end"
    coming = long_grid(into, start, start + GRID_S)
    if coming is None:
        return "short_start"
    going = firmed(out, going, before, downbeat)
    coming = firmed(into, coming, start + GRID_S, downbeat)
    return (going, coming) if going[1].firm else "unsteady_end"


def beat_in(
    x: NDArray[np.float32], period: float, near: float, downbeat: Downbeat | None
) -> float | None:
    found, score = phase(x, RATE, period, near)
    if score >= COMB_MIN:
        return found
    return None if downbeat is None else model_phase(downbeat, x, RATE, period, near)


def placed(
    kept: Kept,
    start: float,
    end: float,
    period: float,
    near: float,
    downbeat: Downbeat | None,
) -> float | None:
    at, x = excerpt(kept, start, end)
    found = beat_in(x, period, (near - at) % period, downbeat)
    return None if found is None else at + found


def lead_of(found: float, period: float) -> float:
    return (found + EARLY_BEAT_S) % period - EARLY_BEAT_S


def first_beat(
    into: Kept, start: float, at: float, beats: BeatGrid, downbeat: Downbeat | None
) -> float | None:
    if not beats.firm:
        return 0.0
    found = placed(
        into, start, start + PHASE_S, beats.period, at + beats.phase, downbeat
    )
    if found is None:
        return None
    return lead_of(found - start, beats.period)


def lead_in(
    into: Kept,
    start: float,
    asked: tuple[float, int, float],
    coming: tuple[float, BeatGrid],
    downbeat: Downbeat | None,
) -> tuple[float, Stretched] | str:
    speed, held, seconds = asked
    stretched = stretch_head(into.blocks, block_at(into, start), speed, held)
    if stretched is None:
        return "short_start"
    at, beats = coming
    period = beats.period / speed
    near = (at + beats.phase - start) / speed % period
    window = int(seconds * RATE)
    found = beat_in(stretched.audio[:window], period, near, downbeat)
    if found is None:
        return "no_phase"
    return lead_of(found, period), stretched


def head(
    into: Kept,
    start: float,
    speed: float,
    made: Stretched | None,
    hand: Handover,
    blocks: int,
) -> tuple[Coming, tuple[float, float, float, float]] | None:
    entry, lead = block_at(into, start), hand.silent_blocks * BLOCK
    begins = lead + hand.silent_frames
    if made is None:
        return unstretched(into, entry, blocks, begins), (speed, 0.0, 0.0, 0.0)
    held = len(made.audio) - made.ramp
    went = made.positions[held + 1] - made.positions[held]
    rest = -(begins + len(made.audio)) % BLOCK
    if len(into.blocks[made.from_block]) < rest:
        return None
    audio = np.concatenate([made.audio, into.blocks[made.from_block][:rest]])
    gone = (made.from_block - entry) * BLOCK + np.arange(rest + 1)
    seconds = second(into, entry) + np.append(made.positions, gone) / RATE
    shape = (speed, held / RATE, made.ramp / RATE, went - 1)
    return (begins, audio, seconds, made.from_block), shape


def on_beat(
    out: Kept,
    into: Kept,
    end: Ending,
    start: float,
    starts: NDArray[np.float64],
    in_levels: BlockLevels,
    downbeat: Downbeat | None,
) -> Draft | str:
    found = measured(out, into, end.end, end.end, start, downbeat)
    if isinstance(found, str):
        return found
    (out_at, out_grid), coming = found
    period, in_grid = out_grid.period, coming[1]
    if in_grid.firm and low_intro(in_levels, start, period):
        return dj(out, into, end, start, starts, found, in_levels, downbeat)
    near = out_at + out_grid.phase
    beat = placed(out, end.end - PHASE_S, end.end, period, near, downbeat)
    if beat is None:
        return "no_phase"
    speed = ratio(period, in_grid.period)
    if in_grid.firm and abs(speed - 1) <= TEMPO_MAX:
        held = int((in_grid.period / speed + HELD_BEATS * period) * RATE)
        taken = lead_in(into, start, (speed, held, PHASE_IN_S), coming, downbeat)
        if not isinstance(taken, str):
            draft = landed(
                out, into, end, start, starts, found, (beat, speed), taken, downbeat
            )
            if isinstance(draft, Draft):
                return draft
    first = first_beat(into, start, *coming, downbeat) or 0.0
    return landed(
        out, into, end, start, starts, found, (beat, 1.0), (first, None), downbeat
    )


def landed(
    out: Kept,
    into: Kept,
    end: Ending,
    start: float,
    starts: NDArray[np.float64],
    sides: Measured,
    beats: tuple[float, float],
    taken: tuple[float, Stretched | None],
    downbeat: Downbeat | None,
) -> Draft | str:
    (out_at, out_grid), (_, in_grid) = sides
    (beat, speed), (lead, stretch), period = beats, taken, out_grid.period
    after = beat + last_beat(beat, period, lead, end.end, end.low) * period
    heard = excerpt(out, after - USUAL_BEATS * period, after)
    found = last_hit(heard, after, period, end.drop) if lead <= CUT_LEAD_MAX_S else None
    hit = after if found is None else found
    at, file_end = hit - lead, second(out, len(out.blocks))
    hand = handover(starts, file_end, at)
    fall = round(min(max(end.end - at, HARD_OVERLAP_S), HARD_FADE_OUT_S) * RATE / BLOCK)
    fall, hold, echo = fall * BLOCK, 0, None
    if found is not None:
        echo_heard = excerpt(into, start, start + ECHO_HEARD_S)[1]
        played = played_beat(downbeat, echo_heard, in_grid.period) / speed
        hand, fall, hold, echo = cut(heard, starts, file_end, at, found, played)
    blocks = ceil((fall if echo is None else len(echo)) / BLOCK)
    shaped = head(into, start, speed, stretch, hand, blocks)
    if shaped is None:
        return "short_start"
    rise = hand.silent_frames + int(HARD_FADE_IN_S * RATE)
    fades = (fall / RATE, rise / RATE, hold / RATE, 1.0, rise / RATE)
    grid_out = Grid(out_grid.bpm, period, beat, out_at, max(end.end, after))
    grid_in = Grid(
        in_grid.bpm, in_grid.period, start + lead * speed, start, start + GRID_S
    )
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
    downbeat: Downbeat | None,
) -> Draft | str:
    found = measured(out, into, end.low, end.drop, start, downbeat)
    if isinstance(found, str):
        return found
    return dj(out, into, end, start, starts, found, in_levels, downbeat)


def dj(
    out: Kept,
    into: Kept,
    end: Ending,
    start: float,
    starts: NDArray[np.float64],
    found: Measured,
    in_levels: BlockLevels,
    downbeat: Downbeat | None,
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
    entry = ceil((begins - into.seconds - 1e-9) * RATE / BLOCK) - into.first
    begins = second(into, entry)
    turn = end.drop - beats * period
    if block_at(out, turn - PHASE_BEFORE_S) < 0:
        return "short_end"
    beat = placed(
        out, turn - PHASE_BEFORE_S, end.drop, period, out_at + out_grid.phase, downbeat
    )
    if beat is None:
        return "no_phase"
    fading = DJ_OUT_BEATS * period * RATE
    held = int(beats * period * RATE + fading)
    seconds = max(PHASE_MIN_S, held / RATE + PHASE_RAMP_S)
    taken = lead_in(into, begins, (speed, held, seconds), (in_at, in_grid), downbeat)
    if isinstance(taken, str):
        return taken
    lead, stretch = taken
    at = on_grid(beat, period, turn, lead)
    hand = handover(starts, second(out, len(out.blocks)), at)
    _, since, full = bass_swap(beat, period, end.drop, at, hand.silent_frames, RATE)
    fall = round((since + fading) / BLOCK)
    shaped = head(into, begins, speed, stretch, hand, fall)
    if shaped is None:
        return "short_start"
    fades = (fall * BLOCK / RATE, since / RATE, since / RATE, DJ_IN_LEVEL, full / RATE)
    grid_out = Grid(out_grid.bpm, period, beat, out_at, end.low)
    grid_in = Grid(
        in_grid.bpm, in_grid.period, begins + lead * speed, begins, begins + GRID_S
    )
    bass = (since / RATE, full / RATE)
    plan = Plan(True, at, begins, at, *shaped[1], *fades, bass, grid_out, grid_in, None)
    return Draft(hand, *shaped[0], fall * BLOCK, since, plan)
