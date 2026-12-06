from dataclasses import replace
from typing import Any

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.beat import grid
from ritmelli.audio.core.deck_test import block
from ritmelli.audio.core.splice import Splice
from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.transition import planner
from ritmelli.audio.transition.beat_plan_test import (
    BEAT,
    CLICKS,
    NEXT,
    SECO,
    decoded,
    music,
)
from ritmelli.audio.transition.beat_plan_test import no_rubber_band as no_rubber_band
from ritmelli.audio.transition.handover import Handover
from ritmelli.audio.transition.levels import second
from ritmelli.audio.transition.planner import VOLUME, Planned
from ritmelli.audio.transition.planner_test import GENERATION, B, kept, played, track
from ritmelli.audio.transition.render import Bend, Draft, eased, render, unstretched

LABELS = [95.0 + n * 5 / 512 for n in range(501)]
BEND = Bend(6500, [block(0.5 + n / 1000) for n in range(501)], LABELS)
SLOW = decoded(music(36.48, 80.0, 0.5, 0.1, BEAT), np.zeros(RATE))


def test_a_handover_after_the_file_of_a_opens_the_splice_with_silent_blocks() -> None:
    out = kept(0.0, 300, track((40, 0.5)))
    splice = Splice(27)
    draft = Draft(
        Handover(3.42, 2, 0), *unstretched(B, 50, 25, 960), 12000, 12000, VOLUME
    )
    assert render(out, 3.42, draft, (1.0, 1.0), splice, GENERATION) == 340
    audio, _ = played(splice)
    assert len(audio) == 27 * 480 and not audio[:960].any() and audio[961] > 0


def test_a_next_track_that_rises_in_no_frame_comes_in_whole_from_its_second() -> None:
    splice = Splice(25)
    draft = Draft(Handover(0.5, 0, 0), *unstretched(B, 50, 25, 0), 12000, 0, VOLUME)
    render(kept(0.0, 0, track((60, 0.5))), 0.5, draft, (0.0, 1.0), splice, GENERATION)
    assert played(splice)[0][:3].tolist() == [0.0, 0.25, 0.25]


def test_a_next_track_off_a_block_plays_its_own_frames_then_eases_onto_one() -> None:
    begins, audio, seconds, took = eased(NEXT, 10, 3, 1201)
    assert (took, (begins + len(audio)) % BLOCK) == (813, 0)
    assert audio[: 3 * BLOCK].tolist() == np.concatenate(NEXT.blocks[10:13]).tolist()
    assert seconds[-1] == pytest.approx(second(NEXT, took))


def test_a_bent_a_comes_in_the_splice_from_the_bent_block_of_the_handover() -> None:
    splice, cross = Splice(25), 95.0 + 300 * 5 / 512
    plan = replace(VOLUME, hold_out=0.04)
    coming = unstretched(B, 0, 25, 0)
    draft = Draft(Handover(cross, 0, 0), *coming, 2400, 2400, plan, None, BEND)
    out = kept(30.0, 6000, track((1000, 0.5)))
    assert render(out, cross, draft, (1.0, 1.0), splice, GENERATION) == 6800
    audio = played(splice)[0]
    assert audio[[0, 480, 960, 1440]] == pytest.approx([0.8, 0.801, 0.802, 0.803])


@pytest.mark.parametrize(
    ("out", "into"),
    [
        (SLOW, decoded(music(40.0, 81.0, 0.1, 0.1, CLICKS))),
        (SECO, NEXT._replace(blocks=NEXT.blocks[:3394])),
    ],
)
def test_the_held_part_and_the_measured_window_play_as_stretched(
    monkeypatch: pytest.MonkeyPatch, out: Kept, into: Kept
) -> None:
    measured: list[NDArray[np.float32]] = []
    drafts: list[Draft] = []

    def heard(*args: Any) -> tuple[float, float]:
        measured.append(args[0])
        return grid.phase(*args)

    def rendered(*args: Any) -> int | None:
        drafts.append(args[2])
        return render(*args)

    monkeypatch.setattr("ritmelli.audio.transition.beat_plan.phase", heard)
    monkeypatch.setattr(planner, "render", rendered)
    made = planner.plan(out, -1000.0, into, 0.0, Splice(3600), GENERATION)
    assert isinstance(made, Planned)
    draft, window = drafts[-1], measured[-1]
    held = round(draft.plan.held * RATE)
    steps = np.diff(draft.seconds[: held + 1]) * RATE
    assert held > 0 and np.abs(steps - draft.plan.speed).max() < 1e-8
    assert np.abs(draft.audio[: len(window)] - window).max() < 1e-6
