from ritmelli.audio import mock, run
from ritmelli.audio.effects import DeckMarked, MarkDeck
from ritmelli.audio.messages import NotifyAt, ReachedMark
from ritmelli.audio.run_test import attached
from ritmelli.audio.run_test import detached as detached
from ritmelli.kernel import Event

MARK = MarkDeck(60.0)


def test_a_mark_sends_notify_at_and_its_reached_mark_posts_deck_marked() -> None:
    sound, posted = attached()
    run.mark_deck(MARK, posted.append)
    run.on_event(ReachedMark(token=1, frame=960))
    assert sound.calls == [NotifyAt(token=1, deck=0, seconds=60.0)]
    assert posted == [DeckMarked(MARK, 960)]


def test_the_memory_sound_marks_at_once_at_frame_0() -> None:
    events: list[Event] = []
    mock.mark_deck(MARK, events.append)
    assert events == [DeckMarked(MARK, 0)]
