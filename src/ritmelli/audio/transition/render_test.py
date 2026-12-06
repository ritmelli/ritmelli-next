from dataclasses import replace

import numpy as np
import pytest

from ritmelli.audio.core.deck_test import block
from ritmelli.audio.core.splice import Splice
from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.transition.beat_plan_test import NEXT
from ritmelli.audio.transition.handover import Handover
from ritmelli.audio.transition.levels import second
from ritmelli.audio.transition.planner import VOLUME
from ritmelli.audio.transition.planner_test import GENERATION, B, kept, played, track
from ritmelli.audio.transition.render import Bend, Draft, render, unstretched

LABELS = [95.0 + n * 5 / 512 for n in range(501)]
BEND = Bend(6500, [block(0.5 + n / 1000) for n in range(501)], LABELS)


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


def test_a_next_track_off_a_block_plays_its_own_frames_to_the_end_of_a_block() -> None:
    begins, audio, seconds, going_on = unstretched(NEXT, 10, 3, 1201)
    assert (going_on, (begins + len(audio)) % BLOCK) == (12, 0)
    assert audio.tolist() == np.concatenate(NEXT.blocks[10:13])[:1199].tolist()
    assert seconds == pytest.approx(second(NEXT, 10) + np.arange(1200) / RATE)


def test_a_bent_a_comes_in_the_splice_from_the_bent_block_of_the_handover() -> None:
    splice, cross = Splice(25), 95.0 + 300 * 5 / 512
    plan = replace(VOLUME, hold_out=0.04)
    coming = unstretched(B, 0, 25, 0)
    draft = Draft(Handover(cross, 0, 0), *coming, 2400, 2400, plan, None, BEND)
    out = kept(30.0, 6000, track((1000, 0.5)))
    assert render(out, cross, draft, (1.0, 1.0), splice, GENERATION) == 6800
    audio = played(splice)[0]
    assert audio[[0, 480, 960, 1440]] == pytest.approx([0.8, 0.801, 0.802, 0.803])
