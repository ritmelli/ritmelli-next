from ritmelli.audio.core.mixer_test import Parts
from ritmelli.audio.messages import (
    BLOCK,
    RATE,
    Continue,
    Continued,
    Held,
    Hold,
    Jump,
    Load,
    Moved,
    NotifyAt,
    ReachedMark,
    Started,
)


def test_a_mark_comes_once_at_the_block_that_plays_its_second() -> None:
    parts = Parts(Load(1, 0, 1, 0.0), NotifyAt(2, 0, 2 * BLOCK / RATE))
    parts.mixer.render()
    parts.play(0.5, 0.5, 0.5, 0.5)
    assert list(parts.outbox) == [Started(1, BLOCK, 0.0), ReachedMark(2, 3 * BLOCK)]


def test_a_held_deck_waits_and_the_mark_comes_at_its_block_after_continue() -> None:
    parts = Parts(Load(1, 0, 1, 0.0))
    parts.mixer.render()
    parts.play(0.5)
    parts.inbox.extend([Hold(2, 0), NotifyAt(3, 0, 0.0)])
    parts.put(0.5)
    parts.mixer.render()
    parts.mixer.render()
    parts.inbox.append(Continue(4, 0))
    parts.mixer.render()
    assert list(parts.outbox) == [
        Started(1, BLOCK, 0.0),
        Held(2, 2 * BLOCK, 0.01),
        Continued(4, 4 * BLOCK, 0.01),
        ReachedMark(3, 4 * BLOCK),
    ]


def test_a_jump_back_takes_the_mark_away() -> None:
    parts = Parts(Load(1, 0, 1, 0.0), NotifyAt(2, 0, 0.015))
    parts.mixer.render()
    parts.play(0.5)
    parts.inbox.append(Jump(3, 0, 2, 0.0))
    parts.mixer.render()
    parts.play(0.5, 0.5, 0.5)
    assert list(parts.outbox) == [Started(1, BLOCK, 0.0), Moved(3, 3 * BLOCK, 0.0)]


def test_a_mark_on_an_empty_deck_or_before_a_load_never_comes() -> None:
    marks = (NotifyAt(1, 0, 0.0), Load(2, 0, 1, 0.0), NotifyAt(3, 0, 0.0))
    parts = Parts(*marks, Load(4, 0, 2, 0.0))
    parts.mixer.render()
    parts.play(0.5, 0.5)
    assert list(parts.outbox) == [Started(4, BLOCK, 0.0)]


def test_a_mark_the_deck_is_already_past_comes_at_its_first_block() -> None:
    parts = Parts(Load(1, 0, 1, 30.0), NotifyAt(2, 0, 10.0))
    parts.mixer.render()
    parts.play(0.5, 0.5)
    assert list(parts.outbox) == [Started(1, BLOCK, 30.0), ReachedMark(2, BLOCK)]
