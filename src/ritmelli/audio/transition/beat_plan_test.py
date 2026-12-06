from dataclasses import astuple
from typing import Any

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.beat import grid
from ritmelli.audio.beat.grid_test import BASS, KICK
from ritmelli.audio.core.splice import Splice
from ritmelli.audio.effects import Plan
from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.stretch.stretch_test import CLICK, unchanged
from ritmelli.audio.transition.planner import Planned, plan
from ritmelli.audio.transition.planner_test import GENERATION, kept, played


def tone(seconds: float, level: float) -> NDArray[np.float64]:
    return level * np.sin(2 * np.pi * 300 * np.arange(round(seconds * RATE)) / RATE)


def music(
    seconds: float, bpm: float, first: float, level: float, hit: NDArray[np.float64]
) -> NDArray[np.float64]:
    x = tone(seconds, level)
    for at in np.round(np.arange(first, seconds, 60 / bpm) * RATE).astype(int):
        x[at : at + len(hit)] += hit[: len(x) - at]
    return x


def decoded(*parts: NDArray[np.float64]) -> Kept:
    x = np.repeat(np.concatenate(parts)[:, None], 2, axis=1).astype(np.float32)
    return kept(0.0, 0, [x[i : i + BLOCK] for i in range(0, len(x), BLOCK)])


def first_click(at_block: int, splice: NDArray[np.float32]) -> float:
    peak = at_block * BLOCK + int(np.argmax(np.abs(splice[: RATE * 3 // 20])))
    return (peak - len(CLICK) // 2) / RATE


def goes_on(into: Kept, planned: Planned, splice: NDArray[np.float32]) -> None:
    frame = round(planned.in_seconds * RATE)
    last = np.concatenate(into.blocks)[frame - BLOCK : frame, 0]
    assert splice[-BLOCK:] == pytest.approx(last, abs=1e-6)
    assert planned.in_from_block == frame // BLOCK


def beats_off_the_grid(p: Plan) -> float:
    assert p.grid_in is not None and p.grid_out is not None
    first = p.at + (p.grid_in.phase - p.start) / p.speed
    beats = (first - p.grid_out.phase) / p.grid_out.period
    return beats - round(beats)


np.set_printoptions(threshold=8)
BEAT = np.r_[0.5 * KICK, np.zeros(len(BASS) - len(KICK)), 0.15 * BASS]
BEAT[len(BASS) : len(BASS) + len(CLICK)] += CLICK
CLICKS = 0.5 * CLICK.astype(np.float64)
CUT = music(36.48, 100.0, 0.5, 0.1, BEAT)
SECO = decoded(CUT, np.zeros(RATE))
NEXT = decoded(music(40.0, 103.0, 0.1, 0.1, CLICKS))
TAIL = kept(0.0, 2000, decoded(CUT[190:], tone(1.5, 0.0079)).blocks[2000:])


@pytest.fixture(autouse=True)
def no_rubber_band(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("ritmelli.audio.stretch.stretch.pitch_back", unchanged)


def test_the_next_track_lands_its_first_beat_on_the_last_hit_of_a_hard_ending() -> None:
    splice = Splice(3600)
    planned = plan(SECO, -1000.0, NEXT, 0.0, splice, GENERATION)
    assert isinstance(planned, Planned)
    audio, seconds = played(splice)
    assert first_click(planned.at_block, audio) == pytest.approx(35.9, abs=0.005)
    goes_on(NEXT, planned, audio)
    assert seconds[-1] == planned.in_seconds
    p = planned.plan
    assert p.beat and p.grid_out and p.grid_in and 0 < p.at - p.cross < 0.01
    assert p.fade_in == p.full_at == pytest.approx(p.at - p.cross + 0.005, abs=1e-4)
    shape = (p.speed, p.held, p.ramp, p.lift, p.fade_out, p.hold_out, p.in_level)
    assert shape == pytest.approx((0.971, 5.4, 29.1, -0.03, 0.067, 0.057, 1), abs=5e-3)
    assert astuple(p.grid_out) == pytest.approx((100, 0.6, 28.7, 16.5, 36.5), abs=0.05)
    assert p.grid_out.end == pytest.approx(36.48, abs=1e-3)
    assert astuple(p.grid_in) == pytest.approx((103, 0.5826, 0.1, 0.0, 20.0), abs=0.05)


def test_a_first_beat_after_the_file_of_a_opens_the_splice_with_silent_blocks() -> None:
    no_hit = tone(36.48, 0.1)[round(35.2 * RATE) :]
    out = decoded(music(35.2, 100.0, 0.5, 0.1, CLICKS), no_hit)
    into, splice = decoded(music(40, 103, 0, 0, CLICKS)), Splice(3600)
    planned = plan(out, 0.0, into, 0.0, splice, GENERATION)
    assert isinstance(planned, Planned) and planned.at_block == len(out.blocks)
    audio, seconds = played(splice)
    assert first_click(planned.at_block, audio) == pytest.approx(36.5, abs=0.005)
    assert seconds[:3] == pytest.approx([0.0, 0.0, 0.0085], abs=1e-3)
    assert beats_off_the_grid(planned.plan) == pytest.approx(0.0, abs=1e-6)


def test_a_next_track_with_no_steady_beat_starts_on_the_beat_at_its_own_tempo() -> None:
    into, splice = decoded(tone(12.0, 0.1)), Splice(1300)
    planned = plan(TAIL, -1000.0, into, 0.0, splice, GENERATION)
    assert isinstance(planned, Planned)
    p = planned.plan
    shape = (p.beat, p.speed, p.held, p.ramp, p.lift, p.fade_out, p.grid_in)
    assert shape == (True, 1.0, 0.0, 0.0, 0.0, 601 / RATE, None)
    audio, _ = played(splice)
    goes_on(into, planned, audio)
    own = np.flatnonzero(np.concatenate(into.blocks)[:, 0])[0]
    begins = (planned.at_block * BLOCK + np.flatnonzero(audio)[0] - own) / RATE
    assert begins == pytest.approx(p.at, abs=1 / RATE)
    assert p.at == pytest.approx(35.9, abs=0.05)


def test_a_next_track_whose_first_beat_is_not_found_starts_on_the_beat() -> None:
    into, splice = decoded(music(40, 103, 8.2, 0.1, CLICKS)), Splice(3600)
    planned = plan(SECO, -1000.0, into, 0.0, splice, GENERATION)
    assert isinstance(planned, Planned)
    p = planned.plan
    assert (p.beat, p.speed, p.held) == (True, 1.0, 0.0)
    assert p.grid_in is not None and p.grid_in.phase == p.start
    assert p.grid_in.bpm == pytest.approx(103, abs=0.5)
    audio, _ = played(splice)
    own = np.flatnonzero(np.concatenate(into.blocks)[:, 0])[0]
    begins = (planned.at_block * BLOCK + np.flatnonzero(audio)[0] - own) / RATE
    assert begins == pytest.approx(p.at, abs=1 / RATE)
    assert p.at == pytest.approx(35.9, abs=0.05)


@pytest.mark.parametrize(
    ("scores", "reason"),
    [((2.99,), "no_phase"), ((3.0, 3.0), None)],
)
def test_a_beat_is_placed_only_where_the_comb_lands_3_times_over_its_mean(
    monkeypatch: pytest.MonkeyPatch, scores: tuple[float, ...], reason: str | None
) -> None:
    given = iter(scores)

    def scored(*args: Any) -> tuple[float, float]:
        return grid.phase(*args)[0], next(given)

    monkeypatch.setattr("ritmelli.audio.transition.beat_plan.phase", scored)
    planned = plan(SECO, 0.0, NEXT, 0.0, Splice(3600), GENERATION)
    assert isinstance(planned, Planned) and planned.plan.reason == reason
