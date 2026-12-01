import numpy as np

from ritmelli.audio.core.deck import Deck


def test_a_hundred_blocks_of_480_by_2_from_second_0_reach_second_1() -> None:
    deck = Deck(100)
    deck.switch(1, 0.0)
    assert all(deck.put(1, np.ones((480, 2), np.float32)) for _ in range(100))
    taken = [deck.take() for _ in range(100)]
    assert {None if b is None else b.shape for b in taken} == {(480, 2)}
    assert deck.seconds == 1.0
