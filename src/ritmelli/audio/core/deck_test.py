import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.messages import BLOCK, CHANNELS


def block(value: float) -> NDArray[np.float32]:
    return np.full((BLOCK, CHANNELS), value, np.float32)


def value(deck: Deck) -> float | None:
    taken = deck.take()
    return None if taken is None else float(taken[0, 0])


def test_the_blocks_come_out_in_order() -> None:
    deck = Deck(3)
    deck.switch(1, 0.0)
    assert all(deck.put(1, block(v)) for v in (1.0, 2.0, 3.0))
    assert [value(deck) for _ in range(4)] == [1.0, 2.0, 3.0, None]


def test_a_block_of_an_older_generation_never_comes_out() -> None:
    deck = Deck(3)
    deck.switch(1, 0.0)
    assert deck.put(1, block(1.0)) and deck.put(1, block(2.0))
    deck.switch(2, 0.0)
    assert value(deck) is None
    assert deck.put(2, block(3.0))
    assert [value(deck), value(deck)] == [3.0, None]


def test_a_full_deck_refuses_and_reuses_a_slot_only_after_the_next_take() -> None:
    deck = Deck(1)
    assert deck.space() == 1
    deck.switch(1, 0.0)
    assert deck.put(1, block(1.0)) and deck.space() == 0
    assert not deck.put(1, block(2.0))
    first = deck.take()
    assert deck.put(1, block(2.0))
    assert first is not None and float(first[0, 0]) == 1.0
    assert value(deck) == 2.0 and deck.put(1, block(3.0))
    assert float(first[0, 0]) == 3.0


def test_a_put_before_its_switch_is_refused_and_the_switch_sets_the_second() -> None:
    deck = Deck(2)
    assert deck.seconds == 0.0 and value(deck) is None
    assert not deck.put(1, block(1.0))
    deck.switch(1, 5.0)
    assert deck.put(1, block(1.0)) and value(deck) == 1.0
    assert not deck.put(2, block(2.0))
    deck.switch(2, 0.0)
    assert deck.seconds == 0.0
    assert deck.put(2, block(2.0)) and value(deck) == 2.0


def test_the_end_of_an_older_generation_does_not_end_the_new_one() -> None:
    deck = Deck(1)
    deck.switch(1, 0.0)
    assert deck.put(1, block(1.0))
    deck.end(1, BLOCK)
    assert not deck.ended
    assert value(deck) == 1.0 and deck.ended
    deck.switch(2, 0.0)
    assert not deck.ended


def test_the_last_block_of_a_short_end_comes_with_zeros() -> None:
    deck = Deck(1)
    deck.switch(1, 2.0)
    assert deck.put(1, block(1.0)) and value(deck) == 1.0
    assert deck.put(1, block(2.0)) and value(deck) == 2.0
    assert deck.put(1, block(3.0)[:100])
    deck.end(1, 2 * BLOCK + 100)
    assert deck.seconds == 2.0 + 2 * 480 / 48000
    last = deck.take()
    assert last is not None and (last[:100] == 3.0).all() and not last[100:].any()
    assert deck.seconds == 2.0 + (2 * 480 + 100) / 48000
