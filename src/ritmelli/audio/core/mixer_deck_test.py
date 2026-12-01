from ritmelli.audio.core.mixer_test import Parts
from ritmelli.audio.messages import (
    BLOCK,
    Continue,
    Continued,
    Held,
    Hold,
    Jump,
    Load,
    Moved,
    MusicGain,
    Started,
)


def test_a_hold_stops_at_the_block_boundary_and_continue_plays_that_block() -> None:
    parts = Parts(MusicGain(1.0), Load(1, 0, 1, 0.0))
    parts.mixer.render()
    assert parts.play(0.25) == [0.25]
    parts.put(0.5)
    parts.inbox.append(Hold(2, 0))
    assert not parts.mixer.render().game.any()
    parts.inbox.append(Continue(3, 0))
    assert float(parts.mixer.render().game[0, 0]) == 0.5
    held, continued = Held(2, 2 * BLOCK, 0.01), Continued(3, 3 * BLOCK, 0.01)
    assert list(parts.outbox) == [Started(1, BLOCK, 0.0), held, continued]


def test_on_an_empty_deck_hold_continue_and_jump_answer_at_once_at_0() -> None:
    parts = Parts(Hold(1, 0), Continue(2, 0), Jump(3, 0, 1, 5.0))
    parts.mixer.render()
    assert list(parts.outbox) == [
        Held(1, 0, 0.0),
        Continued(2, 0, 0.0),
        Moved(3, 0, 0.0),
    ]


def test_a_hold_while_loading_keeps_the_first_block_until_continue() -> None:
    parts = Parts(MusicGain(1.0), Load(1, 0, 1, 7.0), Hold(2, 0))
    parts.mixer.render()
    parts.put(0.5)
    assert not parts.mixer.render().game.any()
    parts.inbox.append(Continue(3, 0))
    assert float(parts.mixer.render().game[0, 0]) == 0.5
    assert list(parts.outbox) == [
        Held(2, 0, 7.0),
        Continued(3, 2 * BLOCK, 7.0),
        Started(1, 2 * BLOCK, 7.0),
    ]
