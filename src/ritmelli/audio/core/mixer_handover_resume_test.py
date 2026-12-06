from ritmelli.audio.core.mixer_handover_test import TwoDecks, start
from ritmelli.audio.messages import (
    BLOCK,
    RATE,
    Continue,
    Continued,
    HandedOver,
    Held,
    Hold,
    Load,
    Started,
)


def test_a_resume_at_the_switch_tells_the_handover_first_and_anchors_the_next() -> None:
    rig = TwoDecks(Load(1, 0, 1, 0.0), start(2, 1, 1))
    rig.write((0.375, 29.98))
    rig.mixer.render()
    rig.put(0, 0.125)
    assert rig.heard(1) == [0.125]
    rig.inbox.append(Hold(3, 0))
    assert rig.heard(1) == [0.0]
    rig.inbox.append(Continue(4, 0))
    assert rig.heard(1) == [0.375]
    held = Held(3, 2 * BLOCK, BLOCK / RATE)
    handed = HandedOver(2, 3 * BLOCK, 29.98, BLOCK / RATE)
    going = Continued(4, 3 * BLOCK, 29.98)
    assert list(rig.outbox) == [Started(1, BLOCK, 0.0), held, handed, going]
