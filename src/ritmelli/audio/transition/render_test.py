import numpy as np
import pytest

from ritmelli.audio.core.splice import Splice
from ritmelli.audio.messages import BLOCK
from ritmelli.audio.transition.beat_plan_test import NEXT
from ritmelli.audio.transition.handover import Handover
from ritmelli.audio.transition.levels import second
from ritmelli.audio.transition.planner import VOLUME
from ritmelli.audio.transition.planner_test import GENERATION, B, kept, played, track
from ritmelli.audio.transition.render import Draft, eased, render, unstretched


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
