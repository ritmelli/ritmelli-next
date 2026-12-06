import threading
from collections import deque
from functools import partial
from typing import override

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.core.deck_test import value
from ritmelli.audio.feeder import Feed, Feeder
from ritmelli.audio.feeder_bend_test import CURVE, SECONDS
from ritmelli.audio.feeder_keep_test import Polls, drained
from ritmelli.audio.feeder_test import Tape, feeding, music, opener
from ritmelli.audio.run_transition_race_test import Contended


def test_a_bend_that_counts_the_list_while_the_read_ends_is_refused(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, lock, deck = Polls(monkeypatch), Contended(), Deck(2)
    bender, counted, played = threading.get_ident(), threading.Event(), list[float]()

    class Overtaken(deque[NDArray[np.float32]]):
        @override
        def __len__(self) -> int:
            size = super().__len__()
            if threading.get_ident() == bender and not counted.is_set():
                counted.set()
                assert value(deck) == 0.0
                assert lock.until("waits")
            return size

    monkeypatch.setattr("ritmelli.audio.feeder.Lock", lambda: lock)
    monkeypatch.setattr("ritmelli.audio.feeder.deque", Overtaken)
    deck.switch(1, 0.0)
    feeder = Feeder(deck, opener(Tape(music(0.0, 1.0, 2.0), None)), 2, 2)
    with feeding(feeder):
        feeder.ask(Feed(1, "a.webm", 0.0, False, False))
        assert polls.began.wait(1)
        bent = feeder.bend(1, 2, CURVE, SECONDS)
        assert polls.until(partial(drained, deck, played))
    assert (bent, played) == (False, [1.0, 2.0])
