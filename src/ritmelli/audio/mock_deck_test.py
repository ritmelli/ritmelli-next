from ritmelli.audio.effects import (
    DeckMoved,
    DeckPaused,
    DeckResumed,
    PauseDeck,
    PositionRead,
    ReadPosition,
    RepeatDeck,
    ResumeDeck,
    SeekDeck,
)
from ritmelli.audio.mock import (
    pause_deck,
    read_position,
    repeat_deck,
    repeats,
    resume_deck,
    seek_deck,
)
from ritmelli.kernel import Event


def test_the_mock_pauses_the_deck_at_frame_0_and_second_0() -> None:
    effect = PauseDeck()
    events: list[Event] = []
    pause_deck(effect, events.append)
    assert events == [DeckPaused(effect, 0, 0.0)]


def test_the_mock_resumes_the_deck_at_frame_0_and_second_0() -> None:
    effect = ResumeDeck()
    events: list[Event] = []
    resume_deck(effect, events.append)
    assert events == [DeckResumed(effect, 0, 0.0)]


def test_the_mock_moves_the_deck_to_the_second_asked() -> None:
    effect = SeekDeck(42.5)
    events: list[Event] = []
    seek_deck(effect, events.append)
    assert events == [DeckMoved(effect, 0, 42.5)]


def test_the_mock_reads_second_0_and_gives_the_tag_back() -> None:
    effect = ReadPosition("mock:one")
    events: list[Event] = []
    read_position(effect, events.append)
    assert events == [PositionRead(ReadPosition("mock:one"), 0.0)]


def test_the_mock_keeps_each_repeat_and_emits_nothing() -> None:
    events: list[Event] = []
    repeat_deck(RepeatDeck(True), events.append)
    assert (repeats, events) == ([RepeatDeck(True)], [])
