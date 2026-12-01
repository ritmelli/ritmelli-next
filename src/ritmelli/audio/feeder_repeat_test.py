import threading
from queue import SimpleQueue
from typing import override

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.core.deck_test import value
from ritmelli.audio.feeder import Decoder, Feed, Feeder
from ritmelli.audio.feeder_test import Tape, feeding, music, opener
from ritmelli.audio.messages import BLOCK, RATE


class Polled(Deck):
    def __init__(self, capacity: int) -> None:
        super().__init__(capacity)
        self.polls: SimpleQueue[bool] = SimpleQueue()

    @override
    def clear_end(self) -> bool:
        cleared = super().clear_end()
        self.polls.put(cleared)
        return cleared


def test_repeat_in_the_feed_plays_the_track_again_from_0_with_no_end() -> None:
    deck = Deck(4)
    deck.switch(1, 2.0)
    opened: list[float] = []
    third = threading.Event()

    def open_decoder(stream: str, seconds: float) -> Decoder:
        opened.append(seconds)
        if len(opened) == 3:
            third.set()
        return Tape(music(1.0, 2.0), None)

    feeder = Feeder(deck, open_decoder, 4, 4)
    with feeding(feeder):
        feeder.ask(Feed(1, "a.webm", 2.0, True))
        assert third.wait(1)
    played = [(value(deck), deck.seconds) for _ in range(5)]
    step = BLOCK / RATE
    assert opened == [2.0, 0.0, 0.0] and not deck.ended
    assert played == [
        (1.0, 2.0 + step),
        (2.0, 2.0 + 2 * step),
        (1.0, step),
        (2.0, 2 * step),
        (None, 2 * step),
    ]


def test_a_marked_end_waits_for_the_rewind_and_a_silent_pass_ends_the_track() -> None:
    deck = Polled(4)
    deck.switch(1, 0.0)
    last = Tape(music(), None)
    decoders = [Tape(music(1.0), None), Tape(music(2.0), None), last]

    def open_decoder(stream: str, seconds: float) -> Decoder:
        deck.rewind()
        return decoders.pop(0)

    feeder = Feeder(deck, open_decoder, 4, 4)
    feeder.set_repeat(True)
    with feeding(feeder):
        feeder.ask(Feed(1, "a.webm", 0.0, False))
        assert not deck.polls.get(timeout=1)
        feeder.set_repeat(True)
        assert value(deck) == 1.0
        assert not any(deck.polls.get(timeout=1) for _ in range(3))
        deck.rewind()
        assert last.closed.wait(1)
    assert [value(deck), value(deck)] == [2.0, None]
    assert deck.failed == "the decoder gave no audio"


def test_the_rewind_of_one_end_leaves_the_next_end_marked() -> None:
    deck = Polled(4)
    deck.switch(1, 0.0)
    third = Tape(music(3.0), None)
    feeder = Feeder(
        deck, opener(Tape(music(1.0), None), Tape(music(2.0), None), third), 4, 4
    )
    with feeding(feeder):
        feeder.ask(Feed(1, "a.webm", 0.0, False))
        assert not deck.polls.get(timeout=1)
        assert value(deck) == 1.0
        deck.rewind()
        while not deck.polls.get(timeout=1):
            pass
        assert not any(deck.polls.get(timeout=1) for _ in range(3))
        assert value(deck) == 2.0
        deck.rewind()
        assert third.closed.wait(1)
    assert value(deck) == 3.0
