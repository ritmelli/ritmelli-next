import pytest

from ritmelli.audio.transition.levels import block_at, second
from ritmelli.audio.transition.planner_test import HARD
from ritmelli.audio.transition.render_test import LABELS

BENT = HARD._replace(bent=(6500, LABELS))


def test_a_bent_track_reads_its_labels_and_10_ms_a_block_before_and_past_them() -> None:
    end = LABELS[500] + 0.01
    found = [second(BENT, block) for block in (499, 500, 800, 1000, 1001)]
    assert found == pytest.approx([94.99, 95.0, LABELS[300], LABELS[500], end])
    near = [94.99, 94.996, LABELS[300] - 0.004, LABELS[300] + 0.004, end, end + 0.02]
    assert [block_at(BENT, at) for at in near] == [499, 500, 800, 800, 1001, 1003]
