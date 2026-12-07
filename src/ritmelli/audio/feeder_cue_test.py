import threading
from functools import partial

import pytest

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.core.deck_test import value
from ritmelli.audio.feeder import Decoder, Feed, Feeder
from ritmelli.audio.feeder_keep_test import Polls, drained, ended, plain
from ritmelli.audio.feeder_test import Tape, feeding, music, opener


def next_track() -> Feed:
    return Feed(1, "b.webm", 0.0, False, False)


def test_a_prepare_keeps_its_blocks_and_holds_them_from_the_deck_past_an_older_cue(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck = Polls(monkeypatch), Deck(8)
    deck.switch(2, 0.0)
    feeder = Feeder(deck, opener(Tape(music(*range(10)), None)), 8, 8, {})
    feeder.cue(1, 0)
    with feeding(feeder):
        feeder.prepare(Feed(2, "c.webm", 0.0, False, False), 4)
        assert polls.began.wait(1)
        assert polls.passed(3)
        kept = plain(feeder.kept())
    assert (kept, deck.space()) == ((2, 0.0, 0, [0, 1, 2, 3], False, None), 8)


def test_a_cue_puts_the_deck_on_from_its_block_with_the_same_decoder(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck, played = Polls(monkeypatch), Deck(200), list[float]()
    tape, opened = Tape(music(*range(400)), None), list[str]()

    def open_decoder(stream: str, seconds: float) -> Decoder:
        opened.append(stream)
        return tape

    feeder = Feeder(deck, open_decoder, 200, 200, {})
    with feeding(feeder):
        feeder.prepare(next_track(), 300)
        assert polls.began.wait(1)
        feeder.cue(1, 2.5)
        deck.switch(1, 2.5)
        assert polls.until(partial(drained, deck, played))
        kept = feeder.kept()
    assert (played, opened, kept) == (list(range(250, 400)), ["b.webm"], None)


def test_a_short_track_read_whole_reaches_the_deck_at_its_pace_and_ends(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck, played = Polls(monkeypatch), Deck(3), list[float]()
    feeder = Feeder(deck, opener(Tape(music(*range(8))[:-240], None)), 3, 3, {})
    with feeding(feeder):
        feeder.prepare(next_track(), 10)
        assert polls.until(partial(ended, feeder))
        feeder.cue(1, 0.02)
        deck.switch(1, 0.02)
        assert polls.until(partial(drained, deck, played))
    assert played == [2, 3, 4, 5, 6, 7]
    assert deck.seconds == pytest.approx(0.075)


def test_a_cue_at_the_end_of_the_list_ends_the_track_with_no_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck = Polls(monkeypatch), Deck(4)
    feeder = Feeder(deck, opener(Tape(music(1.0, 2.0, 3.0), None)), 4, 4, {})
    with feeding(feeder):
        feeder.prepare(next_track(), 4)
        assert polls.until(partial(ended, feeder))
        feeder.cue(1, 0.03)
        deck.switch(1, 0.03)
        assert polls.until(lambda: deck.ended or deck.failed is not None)
    assert (deck.failed, deck.ended) == (None, True)


def test_an_ask_of_another_generation_closes_the_prepared_decoder(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck = Polls(monkeypatch), Deck(4)
    prepared, asked = Tape(music(*range(10)), None), Tape(music(7.0), None)
    feeder = Feeder(deck, opener(prepared, asked), 4, 4, {})
    with feeding(feeder):
        feeder.prepare(next_track(), 4)
        assert polls.began.wait(1)
        deck.switch(2, 0.0)
        feeder.ask(Feed(2, "c.webm", 0.0, False, False))
        assert prepared.closed.wait(1) and asked.closed.wait(1)
    assert [value(deck), value(deck)] == [7.0, None]


def test_repeat_after_the_cue_plays_the_track_again_from_its_first_block(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck = Polls(monkeypatch), Deck(6)
    opened: list[float] = []
    third = threading.Event()

    def open_decoder(stream: str, seconds: float) -> Decoder:
        opened.append(seconds)
        if len(opened) == 3:
            third.set()
        return Tape(music(0.0, 1.0, 2.0, 3.0), None)

    feeder = Feeder(deck, open_decoder, 6, 6, {})
    with feeding(feeder):
        feeder.prepare(next_track(), 8)
        assert polls.until(partial(ended, feeder))
        feeder.set_repeat(True)
        feeder.cue(1, 0.02)
        deck.switch(1, 0.02)
        assert third.wait(1)
    assert [value(deck) for _ in range(7)] == [2, 3, 0, 1, 2, 3, None]
