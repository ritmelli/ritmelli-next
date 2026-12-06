import threading
from functools import partial
from typing import override

import pytest

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.core.deck_test import value
from ritmelli.audio.feeder import Feed, Feeder
from ritmelli.audio.feeder_keep_test import Polls, ended
from ritmelli.audio.feeder_test import Frozen, Tape, Waits, feeding, music, opener
from ritmelli.audio.tuning import STREAM_AHEAD


class Failing(Deck):
    def __init__(self, capacity: int) -> None:
        super().__init__(capacity)
        self.failing = threading.Event()

    @override
    def fail(self, generation: int, reason: str) -> None:
        super().fail(generation, reason)
        self.failing.set()


def test_a_stream_waits_with_3000_blocks_kept(monkeypatch: pytest.MonkeyPatch) -> None:
    deck = Deck(3100)
    deck.switch(1, 0.0)
    waits = Waits(monkeypatch)
    tape = Tape(music(*range(3001)), None)
    feeder = Feeder(deck, opener(tape), 200, int(STREAM_AHEAD), {})
    with feeding(feeder):
        feeder.ask(Feed(1, "https://a", 0.0, False, False))
        assert waits.began.wait(1)
    assert 3100 - deck.space() == 3000


def test_a_stream_read_to_its_end_keeps_on_the_deck_only_what_a_file_keeps(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck = Polls(monkeypatch), Deck(8)
    deck.switch(1, 0.0)
    feeder = Feeder(deck, opener(Tape(music(*range(12)), None)), 2, 8, {})
    with feeding(feeder):
        feeder.ask(Feed(1, "https://a", 0.0, False, False))
        feeder.keep(1)
        assert polls.until(partial(ended, feeder))
        played = [value(deck) for _ in range(7)]
        assert polls.passed(2)
        on_deck = 8 - deck.space()
    assert (played, on_deck) == (list(range(7)), 2)


def test_a_halt_frees_a_stuck_read_and_marks_nothing() -> None:
    deck = Deck(2)
    deck.switch(1, 0.0)
    frozen = Frozen()
    feeder = Feeder(deck, opener(frozen), 2, 2, {})
    with feeding(feeder):
        feeder.ask(Feed(1, "https://a", 0.0, False, False))
        assert frozen.reading.wait(1)
        feeder.halt()
        assert frozen.let_go.wait(1)
    assert deck.failed is None


def test_a_decoder_that_does_not_open_fails_and_the_next_request_plays() -> None:
    deck = Failing(2)
    deck.switch(1, 0.0)
    after = Tape(music(2.0), None)
    feeder = Feeder(deck, opener(FileNotFoundError("no ffmpeg"), after), 2, 2, {})
    with feeding(feeder):
        feeder.ask(Feed(1, "a.webm", 0.0, False, False))
        assert deck.failing.wait(1)
        failed = deck.failed
        deck.switch(2, 0.0)
        feeder.ask(Feed(2, "a.webm", 0.0, False, False))
        assert after.closed.wait(1)
    assert failed == "no ffmpeg" and value(deck) == 2.0
