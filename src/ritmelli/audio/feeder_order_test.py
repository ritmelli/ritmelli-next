import threading

import pytest

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.feeder import Decoder, Feed, Feeder
from ritmelli.audio.feeder_test import Frozen, Tape, Waits, feeding, music, opener


def test_a_block_read_before_the_switch_plays(monkeypatch: pytest.MonkeyPatch) -> None:
    deck = Deck(2)
    waits = Waits(monkeypatch)
    tape = Tape(music(1.0), None)
    feeder = Feeder(deck, opener(tape), 2, 2)
    with feeding(feeder):
        feeder.ask(Feed(1, "a.webm", 0.0, False, False))
        assert waits.began.wait(1)
        deck.switch(1, 0.0)
        assert tape.closed.wait(1)
    played = deck.take()
    assert played is not None and (played == 1.0).all()
    assert deck.ended and deck.seconds == 0.01


def test_a_new_ask_while_the_decoder_opens_closes_it_unread() -> None:
    deck = Deck(2)
    opening, opened = threading.Event(), threading.Event()
    first, second = Frozen(), Tape(music(2.0), None)
    streams: list[str] = []

    def open_decoder(stream: str, seconds: float) -> Decoder:
        streams.append(stream)
        if stream == "c.webm":
            return second
        opening.set()
        opened.wait(1)
        return first

    feeder = Feeder(deck, open_decoder, 2, 2)
    with feeding(feeder):
        feeder.ask(Feed(1, "a.webm", 0.0, False, False))
        assert opening.wait(1)
        feeder.ask(Feed(2, "b.webm", 0.0, False, False))
        feeder.ask(Feed(3, "c.webm", 0.0, False, False))
        deck.switch(3, 0.0)
        opened.set()
        assert second.closed.wait(1)
    assert streams == ["a.webm", "c.webm"]


def test_a_halt_after_the_track_ended_closes_nothing() -> None:
    deck = Deck(2)
    deck.switch(1, 0.0)
    tape = Tape(music(1.0), None)
    feeder = Feeder(deck, opener(tape), 2, 2)
    with feeding(feeder):
        feeder.ask(Feed(1, "a.webm", 0.0, False, False))
        assert tape.closed.wait(1)
    tape.closed.clear()
    before = set(threading.enumerate())
    feeder.halt()
    for thread in set(threading.enumerate()) - before:
        thread.join(1)
    assert not tape.closed.is_set()
