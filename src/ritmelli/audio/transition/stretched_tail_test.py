import pytest

from ritmelli.audio.core.splice import Splice
from ritmelli.audio.feeder import Kept
from ritmelli.audio.transition import beat_plan_test, fade_plan_test
from ritmelli.audio.transition.beat_plan_test import no_rubber_band as no_rubber_band
from ritmelli.audio.transition.planner import Planned, plan
from ritmelli.audio.transition.planner_test import GENERATION
from ritmelli.audio.tuning import SPLICE_BLOCKS


def cut_at(into: Kept, block: int, frames: int) -> Kept:
    return into._replace(blocks=[*into.blocks[:block], into.blocks[block][:frames]])


@pytest.mark.parametrize(
    ("out", "into", "block", "frames", "expected"),
    [
        (beat_plan_test.SECO, beat_plan_test.NEXT, 3392, 215, (True, False, None)),
        (beat_plan_test.SECO, beat_plan_test.NEXT, 3392, 216, (True, True, None)),
        (
            fade_plan_test.OUT,
            fade_plan_test.INTRO,
            3442,
            333,
            (False, False, "short_start"),
        ),
        (fade_plan_test.OUT, fade_plan_test.INTRO, 3442, 334, (True, True, None)),
    ],
)
def test_a_stretched_next_track_needs_the_rest_frames_of_the_block_after_its_stretch(
    out: Kept,
    into: Kept,
    block: int,
    frames: int,
    expected: tuple[bool, bool, str | None],
) -> None:
    planned = plan(
        out,
        -1000.0,
        cut_at(into, block, frames),
        0.0,
        Splice(int(SPLICE_BLOCKS)),
        GENERATION,
    )
    assert isinstance(planned, Planned)
    p = planned.plan
    assert (p.beat, p.held > 0, p.reason) == expected
