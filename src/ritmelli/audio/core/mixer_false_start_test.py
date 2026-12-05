from ritmelli.audio.core.mixer_handover_cut_test import overlapping
from ritmelli.audio.messages import Load, StartTransition


def test_a_false_start_after_a_cut_plays_no_block_left_in_the_splice() -> None:
    rig = overlapping()
    rig.inbox.append(Load(3, 0, 3, 40.0))
    rig.heard(1)
    rig.put(0, 0.25, 0.25)
    rig.inbox.append(StartTransition(4, 0, 1, 9, 4, 0, 30.0, 0.0, 1, 1, 7))
    assert rig.heard(2) == [0.25, 0.0]
