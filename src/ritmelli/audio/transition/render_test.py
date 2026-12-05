from ritmelli.audio.core.splice import Splice
from ritmelli.audio.transition.handover import Handover
from ritmelli.audio.transition.planner import VOLUME
from ritmelli.audio.transition.planner_test import GENERATION, B, kept, played, track
from ritmelli.audio.transition.render import Draft, render, unstretched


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
