from collections.abc import Sequence
from math import ceil
from typing import NamedTuple

import numpy as np
from numpy.typing import NDArray
from scipy import signal

from ritmelli.audio.core.splice import Splice
from ritmelli.audio.effects import Plan
from ritmelli.audio.feeder import Kept, relabel
from ritmelli.audio.messages import BLOCK, CHANNELS, RATE
from ritmelli.audio.stretch.stretch import Stretched, ramp_frames, vinyl
from ritmelli.audio.transition.handover import Handover
from ritmelli.audio.transition.levels import block_at, second
from ritmelli.audio.transition.tuning import BASS_HZ

Coming = tuple[int, NDArray[np.float32], NDArray[np.float64], int]
LOW_PASS = signal.butter(2, BASS_HZ, output="sos", fs=RATE)
HIGH_PASS = np.vstack(
    [signal.butter(2, BASS_HZ, "highpass", output="sos", fs=RATE)] * 2
)


class Bend(NamedTuple):
    first: int
    blocks: Sequence[NDArray[np.float32]]
    seconds: Sequence[float]


class Draft(NamedTuple):
    hand: Handover
    begins: int
    audio: NDArray[np.float32]
    seconds: NDArray[np.float64]
    from_block: int
    fall: int
    rise: int
    plan: Plan
    echo: NDArray[np.float64] | None = None
    bend: Bend | None = None


def as_played(out: Kept, bend: Bend | None) -> Kept:
    if bend is None:
        return out
    blocks = [*out.blocks[: bend.first - out.first], *bend.blocks]
    return out._replace(blocks=blocks, bent=relabel(out.bent, bend.first, bend.seconds))


def unstretched(into: Kept, entry: int, blocks: int, begins: int) -> Coming:
    audio = np.concatenate(into.blocks[entry : entry + blocks])
    ends = (second(into, entry), second(into, entry + blocks))
    return begins, audio, np.linspace(*ends, len(audio) + 1), entry + blocks


def eased(into: Kept, entry: int, blocks: int, begins: int) -> Coming:
    took = min(len(into.blocks) - 1, entry + blocks + ramp_frames(1.0) // BLOCK)
    off = (begins + BLOCK // 2) % BLOCK - BLOCK // 2
    held, made = blocks * BLOCK, (took - entry) * BLOCK - off
    moved = np.interp(np.arange(made + 1), (0, held, made), (0, held, made + off))
    audio = vinyl(np.concatenate(into.blocks[entry:took]), moved[:-1])
    return begins, audio, second(into, entry) + moved / RATE, took


def fit_ramp(
    made: Stretched, window: int, begins: int
) -> tuple[NDArray[np.float32], NDArray[np.float64]]:
    off = (begins + len(made.audio) + BLOCK // 2) % BLOCK - BLOCK // 2
    frames = len(made.audio) - off
    rise = np.linspace(0.0, 1.0, frames - window + 1)
    at = np.arange(frames + 1, dtype=np.float64)
    at[window:] += off * (rise - np.sin(2 * np.pi * rise) / (2 * np.pi))
    read = at[:-1]
    positions = np.interp(read, np.arange(len(made.audio)), made.positions)
    return vinyl(made.audio, read), positions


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
    played = as_played(out, draft.bend)
    handed = block_at(played, cross) - lead
    frames, plan = draft.fall, draft.plan
    mix = np.zeros_like(audio, shape=(count, BLOCK, CHANNELS))
    blocks = played.blocks[handed : handed + ceil(frames / BLOCK)]
    for index, block in enumerate(blocks):
        mix[index, : len(block)] = block
    flat = mix.reshape(count * BLOCK, CHANNELS)
    flat[frames:] = 0
    after = np.arange(count * BLOCK) - lead * BLOCK
    if plan.bass is not None:
        start, end = (round(at * RATE) for at in plan.bass)
        stays = np.interp(after[:frames], (start, end), (1.0, 0.0))[:, None]
        high = signal.sosfilt(HIGH_PASS, flat[:frames], axis=0)
        flat[:frames] = high + stays * (flat[:frames] - high)
        low = signal.sosfiltfilt(LOW_PASS, audio[: end - begins], axis=0)
        audio[: end - begins] -= stays[begins:end] * low
    hold = round(plan.hold_out * RATE)
    fade = np.arange(frames - hold) / (frames - hold) * (np.pi / 2)
    flat[:frames] *= gains[0]
    flat[hold:frames] *= np.cos(fade)[:, None]
    if draft.echo is not None:
        flat[: len(draft.echo)] += draft.echo * gains[0]
    splice.write_outgoing(mix, gains[0])
    rise = np.minimum(after[begins:] / max(draft.rise, 1), 1.0)
    level = plan.in_level * np.sin(rise * (np.pi / 2))
    full = round(plan.full_at * RATE)
    level += np.interp(after[begins:], (draft.rise, full), (0.0, 1 - plan.in_level))
    flat[begins:] += audio * (level * gains[1])[:, None]
    ends = (np.arange(count) + 1) * BLOCK - begins
    seconds = np.interp(ends, np.arange(len(draft.seconds)), draft.seconds)
    for index in range(count):
        splice.write(index, mix[index], float(seconds[index]))
    splice.seal(generation, count)
    return out.first + handed
