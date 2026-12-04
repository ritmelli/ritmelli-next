import numpy as np

from ritmelli.audio.core.splice import Splice
from ritmelli.audio.transition.handover import Handover, handover
from ritmelli.audio.transition.levels import second
from ritmelli.audio.transition.planner_test import GENERATION, B, kept, played, track
from ritmelli.audio.transition.render import render


def test_a_handover_after_the_file_of_a_opens_the_splice_with_silent_blocks() -> None:
    out = kept(0.0, 300, track((40, 0.5)))
    starts = np.array([second(out, block) for block in range(40)])
    assert handover(starts, second(out, 40), 3.425) == Handover(3.42, 2, 240)
    splice = Splice(27)
    assert render(out, 3.42, 2, B, 50, 25, (1.0, 1.0), splice, GENERATION) == 340
    audio, _ = played(splice)
    assert len(audio) == 27 * 480 and not audio[:960].any() and audio[961] > 0
