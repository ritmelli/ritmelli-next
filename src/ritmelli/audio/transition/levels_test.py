import pytest

from ritmelli.audio.transition.levels import block_at, second
from ritmelli.audio.transition.planner_test import HARD
from ritmelli.audio.transition.render_test import LABELS

BENT = HARD._replace(bent=(6500, LABELS))


def test_a_bent_track_reads_its_labels_from_the_bend_and_its_blocks_before() -> None:
    end = LABELS[500] + 0.01
    found = [second(BENT, block) for block in (499, 500, 800, 1000, 1001)]
    assert found == pytest.approx([94.99, 95.0, LABELS[300], LABELS[500], end])
    near = [94.99, 94.996, LABELS[300] - 0.004, LABELS[300] + 0.004, end]
    assert [block_at(BENT, at) for at in near] == [499, 500, 800, 800, 1001]
