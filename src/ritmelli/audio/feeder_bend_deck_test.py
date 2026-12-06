import threading
import tracemalloc
from collections.abc import Sequence
from functools import partial
from time import sleep
from typing import override

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.core.deck import Deck, Offer
from ritmelli.audio.core.deck_test import block, value
from ritmelli.audio.feeder import Feed, Feeder
from ritmelli.audio.feeder_bend_test import CURVE, SECONDS, read_to_its_end, take
from ritmelli.audio.feeder_keep_test import Polls, drained, ended, plain
from ritmelli.audio.feeder_test import Tape, feeding, music, opener

LONGER = [*CURVE[:2], block(22.0), block(23.0)[:240]]


class Offered(Deck):
    def __init__(self, capacity: int) -> None:
        super().__init__(capacity)
        self.made = threading.Event()

    @override
    def offer(
        self, blocks: Sequence[NDArray[np.float32]], seconds: Sequence[float]
    ) -> Offer:
        made = super().offer(blocks, seconds)
        self.made.set()
        return made


def bending(
    feeder: Feeder,
    first: int,
    blocks: Sequence[NDArray[np.float32]] = CURVE,
    seconds: Sequence[float] = SECONDS,
) -> tuple[threading.Thread, list[bool]]:
    bent: list[bool] = []

    def bend() -> None:
        bent.append(feeder.bend(1, first, blocks, seconds))

    thread = threading.Thread(target=bend, daemon=True)
    thread.start()
    return thread, bent


def sounds(deck: Deck, played: list[float]) -> None:
    while not deck.ended:
        taken = value(deck)
        if taken is not None:
            played.append(taken)
        sleep(0)


def test_a_bend_from_a_block_on_the_deck_not_taken_yet_plays_its_blocks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck = Polls(monkeypatch), Offered(2)
    with read_to_its_end(polls, deck) as feeder:
        heard = [take(deck, polls)]
        assert polls.passed(2)
        thread, bent = bending(feeder, 1)
        assert deck.made.wait(1)
        heard += [take(deck, polls) for _ in range(3)]
        thread.join(1)
        kept = plain(feeder.kept())
    assert (bent, kept, deck.ended) == (
        [True],
        (1, 0.0, 0, [0, 20, 21, 22], True, None),
        True,
    )
    assert [each[0] for each in heard] == [0, 20, 21, 22]
    seconds = [each[1] for each in heard]
    assert seconds == pytest.approx([0.01, 0.51, 0.61, 0.705])


def test_a_bend_waits_while_the_deck_takes_nothing_and_its_next_take_answers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck = Polls(monkeypatch), Offered(2)
    with read_to_its_end(polls, deck) as feeder:
        heard = [take(deck, polls), take(deck, polls)]
        assert polls.passed(2)
        thread, bent = bending(feeder, 2)
        assert deck.made.wait(1) and polls.passed(5)
        waited = [*bent]
        heard += [take(deck, polls) for _ in range(3)]
        thread.join(1)
    assert (waited, bent) == ([], [True])
    assert [each[0] for each in heard] == [0, 1, 20, 21, 22]


def test_a_bend_from_a_taken_block_or_while_the_deck_halts_is_refused(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck = Polls(monkeypatch), Offered(2)
    with read_to_its_end(polls, deck) as feeder:
        heard = [take(deck, polls)]
        assert polls.passed(2)
        thread, late = bending(feeder, 0, LONGER, [0.5, 0.6, 0.7, 0.8])
        assert deck.made.wait(1)
        heard.append(take(deck, polls))
        thread.join(1)
        deck.made.clear()
        assert polls.passed(2)
        thread, halted = bending(feeder, 3)
        assert deck.made.wait(1)
        feeder.halt()
        thread.join(1)
        rest = [value(deck) for _ in range(3)]
    assert (late, halted) == ([False], [False])
    assert ([each[0] for each in heard], rest) == ([0, 1], [2, 3, None])


def test_a_bend_on_a_deck_that_holds_the_end_of_the_read_is_refused(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck, played = Polls(monkeypatch), Deck(8), list[float]()
    deck.switch(1, 0.0)
    feeder = Feeder(deck, opener(Tape(music(*range(4)), None)), 8, 8)
    with feeding(feeder):
        feeder.ask(Feed(1, "a.webm", 0.0, False, False))
        feeder.keep(1)
        assert polls.until(partial(ended, feeder))
        bent = feeder.bend(1, 2, CURVE, SECONDS)
        assert polls.until(partial(drained, deck, played))
    assert (bent, played) == (False, [0, 1, 2, 3])


def test_a_bend_racing_the_takes_of_the_sound_plays_each_block_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck, played = Polls(monkeypatch), Deck(4), list[float]()
    deck.switch(1, 0.0)
    feeder = Feeder(deck, opener(Tape(music(*range(40)), None)), 4, 4)
    curve = [block(100.0 + n) for n in range(8)]
    with feeding(feeder):
        feeder.ask(Feed(1, "a.webm", 0.0, False, False))
        feeder.keep(1)
        sound = threading.Thread(target=sounds, args=(deck, played), daemon=True)
        sound.start()
        assert polls.until(partial(ended, feeder))
        first = min(len(played) + 2, 36)
        bent = feeder.bend(1, first, curve, [n / 10 for n in range(8)])
        sound.join(1)
    old = list(range(40))
    assert played == ([*old[:first], *range(100, 108)] if bent else old)


def test_the_take_that_answers_an_offer_copies_it_into_the_ring_with_no_array() -> None:
    deck = Deck(4)
    deck.switch(1, 0.0)
    assert all(deck.put(1, block(n)) for n in range(4))
    early = [value(deck) for _ in range(3)]
    assert all(deck.put(1, block(n)) for n in range(4, 7))
    offer = deck.offer([block(20.0), block(21.0), block(22.0)], [0.5, 0.6, 0.7])
    tracemalloc.start()
    try:
        taken = deck.take()
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    answer = deck.answer(offer)
    rest = [(value(deck), deck.seconds) for _ in range(3)]
    again = deck.answer(offer)
    deck.withdraw()
    after = value(deck)
    assert taken is not None and float(taken[0, 0]) == 3.0
    assert peak < block(0.0).nbytes
    assert (early, answer, again, after) == ([0.0, 1.0, 2.0], True, True, None)
    assert [each[0] for each in rest] == [20.0, 21.0, 22.0]
    assert [each[1] for each in rest] == pytest.approx([0.51, 0.61, 0.71])
