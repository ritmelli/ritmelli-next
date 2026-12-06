import math
from functools import partial

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.feeder import Feed, Feeder
from ritmelli.audio.feeder_cue_test import next_track
from ritmelli.audio.feeder_keep_test import Polls, ended
from ritmelli.audio.feeder_test import Tape, feeding, opener
from ritmelli.audio.messages import BLOCK, CHANNELS, RATE

INSIDE = 2 * BLOCK + 37


def numbered(frames: int) -> NDArray[np.float32]:
    return np.repeat(np.arange(frames, dtype=np.float32)[:, None], CHANNELS, axis=1)


def heard(deck: Deck, taken: list[NDArray[np.float32]]) -> bool:
    while (block := deck.take()) is not None:
        taken.append(block[:, 0].copy())
    return deck.ended


def from_inside(frames: int) -> list[float]:
    return [*range(INSIDE, frames), *[0.0] * (-(frames - INSIDE) % BLOCK)]


def test_a_cue_inside_a_block_plays_on_from_that_frame_and_keeps_the_seconds_true(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck, taken = Polls(monkeypatch), Deck(4), list[NDArray[np.float32]]()
    feeder = Feeder(deck, opener(Tape(numbered(12 * BLOCK + 100), None)), 4, 4, {})
    with feeding(feeder):
        feeder.prepare(next_track(), 6)
        assert polls.began.wait(1)
        feeder.cue(1, INSIDE / RATE)
        deck.switch(1, INSIDE / RATE)
        assert polls.until(lambda: deck.space() == 0)
        feeder.keep(1)
        assert polls.until(lambda: feeder.kept() is not None)
        assert polls.until(partial(heard, deck, taken))
        kept = feeder.kept()
    assert kept is not None and {b.dtype for b in kept.blocks} == {np.dtype(np.float32)}
    at = kept.seconds * RATE + kept.first * BLOCK
    assert (at, kept.blocks[0][0, 0]) == pytest.approx((INSIDE, INSIDE))
    assert np.concatenate(taken).tolist() == from_inside(12 * BLOCK + 100)


def test_a_cue_inside_a_block_of_a_track_read_to_its_end_plays_to_its_last_frame(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck, taken = Polls(monkeypatch), Deck(8), list[NDArray[np.float32]]()
    feeder = Feeder(deck, opener(Tape(numbered(5 * BLOCK + 100), None)), 8, 8, {})
    with feeding(feeder):
        feeder.prepare(next_track(), 10)
        assert polls.until(partial(ended, feeder))
        feeder.cue(1, INSIDE / RATE)
        deck.switch(1, INSIDE / RATE)
        assert polls.until(partial(heard, deck, taken))
    assert np.concatenate(taken).tolist() == from_inside(5 * BLOCK + 100)


def test_a_swap_right_after_a_cue_inside_a_block_goes_on_from_the_same_frame(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck, taken = Polls(monkeypatch), Deck(4), list[NDArray[np.float32]]()
    audio = numbered(12 * BLOCK + 100)
    feeder = Feeder(deck, opener(Tape(audio, None), Tape(audio, None)), 4, 4, {})
    with feeding(feeder):
        feeder.prepare(next_track(), 6)
        assert polls.began.wait(1)
        feeder.swap(Feed(1, "c.webm", 0.0, False, False), math.inf)
        feeder.cue(1, INSIDE / RATE)
        deck.switch(1, INSIDE / RATE)
        assert polls.until(partial(heard, deck, taken))
    assert np.concatenate(taken).tolist() == from_inside(12 * BLOCK + 100)
