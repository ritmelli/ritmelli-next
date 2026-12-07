import math
import threading
from functools import partial

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.core.deck_test import value
from ritmelli.audio.feeder import Feed, Feeder
from ritmelli.audio.feeder_cue_test import next_track
from ritmelli.audio.feeder_keep_test import Polls, drained
from ritmelli.audio.feeder_order_test import INSIDE, from_inside, heard, numbered
from ritmelli.audio.feeder_test import Tape, feeding, music, opener
from ritmelli.audio.loudness.meter_test import tone
from ritmelli.audio.loudness_level_test import Measures
from ritmelli.audio.messages import BLOCK, RATE


class Clicks:
    def __init__(self, blocks: int, odd: dict[str, Tape] | None = None) -> None:
        self.blocks = blocks
        self.odd = odd or {}
        self.opened: list[tuple[str, int]] = []
        self.tapes: dict[str, Tape] = {}
        self.changed = threading.Condition()

    def __call__(self, stream: str, seconds: float) -> Tape:
        first = round(seconds * RATE / BLOCK)
        start = max(first * BLOCK - (480 if first % 2 else 1008), 0)
        audio = music(*range(start // BLOCK, self.blocks))[start % BLOCK :]
        tape = self.odd.get(stream) or Tape(audio, None)
        with self.changed:
            self.opened.append((stream, first))
            self.tapes[stream] = tape
            self.changed.notify_all()
        return tape

    def wait(self, opened: int) -> bool:
        with self.changed:
            return self.changed.wait_for(lambda: len(self.opened) >= opened, 1)


def full(deck: Deck) -> bool:
    return deck.space() == 0


def test_a_swap_that_comes_at_its_last_second_leaves_the_stream_on(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck, clicks, played = Polls(monkeypatch), Deck(2), Clicks(6), list[float]()
    deck.switch(1, 0.0)
    feeder = Feeder(deck, clicks, 2, 2, {})
    with feeding(feeder):
        feeder.ask(Feed(1, "https://a", 0.0, False, False))
        assert polls.until(partial(full, deck)) and polls.passed(1)
        feeder.swap(Feed(1, "a.webm", 0.0, False, False), 0.03)
        taken = value(deck)
        assert polls.until(partial(drained, deck, played))
    assert clicks.opened == [("https://a", 0)]
    assert [taken, *played] == [0.0, 1.0, 2.0, 3.0, 4.0, 5.0]


def test_only_a_file_that_fails_or_gives_no_audio_leaves_the_stream_on_and_says_why(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    polls, deck, played = Polls(monkeypatch), Deck(2), list[float]()
    taken: list[float | None] = []
    deck.switch(1, 0.0)
    bad, empty = Tape(music(), RuntimeError("exit code 1")), Tape(music(), None)
    other = Tape(music(*range(10, 16)), None)
    clicks = Clicks(6, {"bad.webm": bad, "empty.webm": empty, "other.webm": other})
    feeder = Feeder(deck, clicks, 2, 2, {})
    with feeding(feeder):
        feeder.ask(Feed(1, "https://a", 0.0, False, False))
        for stream in ("bad.webm", "empty.webm", "other.webm"):
            assert polls.until(partial(full, deck)) and polls.passed(1)
            feeder.swap(Feed(1, stream, 0.0, False, False), math.inf)
            taken.append(value(deck))
        assert polls.until(partial(drained, deck, played))
    assert [*taken, *played] == [0.0, 1.0, 2.0, 3.0, 4.0, 15.0]
    assert clicks.opened == [(name, 0) for name in ["https://a", *clicks.odd]]
    assert bad.closed.is_set() and empty.closed.is_set()
    assert capsys.readouterr().err.splitlines() == [
        "the deck keeps its stream: exit code 1",
        "the deck keeps its stream: the new stream gave no audio from there",
    ]


def test_a_pass_of_repeat_after_a_swap_reads_the_file_from_0(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck, clicks = Polls(monkeypatch), Deck(2), Clicks(4)
    deck.switch(1, 0.0)
    feeder = Feeder(deck, clicks, 2, 2, {})
    with feeding(feeder):
        feeder.ask(Feed(1, "https://a", 0.0, False, True))
        assert polls.until(partial(full, deck)) and polls.passed(1)
        feeder.swap(Feed(1, "a.webm", 0.0, False, False), math.inf)
        played = [value(deck), value(deck)]
        assert polls.until(lambda: len(clicks.opened) == 3)
    assert played == [0.0, 1.0]
    assert clicks.opened == [("https://a", 0), ("a.webm", 0), ("a.webm", 0)]
    assert clicks.tapes["https://a"].closed.is_set()


def test_a_swap_once_the_stream_was_read_to_its_end_changes_nothing_on_repeat(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck, clicks = Polls(monkeypatch), Deck(4), Clicks(1)
    deck.switch(1, 0.0)
    feeder = Feeder(deck, clicks, 4, 4, {})
    with feeding(feeder):
        feeder.ask(Feed(1, "https://a", 0.0, False, False))
        assert polls.until(lambda: "https://a" in clicks.tapes)
        assert clicks.tapes["https://a"].closed.wait(1)
        feeder.swap(Feed(1, "a.webm", 0.0, False, False), math.inf)
        feeder.set_repeat(True)
        deck.rewind()
        assert polls.until(lambda: len(clicks.opened) == 5) and polls.passed(1)
    assert clicks.opened == [("https://a", 0)] * 5


def test_a_swap_ends_the_measure_of_the_stream(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck = Polls(monkeypatch), Measures(1000)
    deck.switch(1, 0.0)
    stream, file = Tape(tone(12.0, 0.01), None), Tape(tone(31.0, 0.5), None)
    feeder = Feeder(deck, opener(stream, file), 1000, 1000, {})
    with feeding(feeder):
        feeder.ask(Feed(1, "https://a", 0.0, True, False))
        assert polls.until(partial(full, deck))
        feeder.swap(Feed(1, "a.webm", 0.0, False, False), math.inf)
        assert polls.until(partial(drained, deck, []))
    assert [(n, gain, whole) for n, _, gain, whole in deck.measures] == [
        (800, 9.0, False)
    ]


def test_a_swap_right_after_a_cue_inside_a_block_goes_on_from_the_same_frame(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    polls, deck, taken = Polls(monkeypatch), Deck(4), list[NDArray[np.float32]]()
    audio, played = numbered(12 * BLOCK + 100), from_inside(12 * BLOCK + 100)
    audio[2000:3500] = 0.0
    played[2000 - INSIDE : 3500 - INSIDE] = [0.0] * 1500
    feeder = Feeder(deck, opener(Tape(audio, None), Tape(audio, None)), 4, 4, {})
    with feeding(feeder):
        feeder.prepare(next_track(), 6)
        assert polls.began.wait(1)
        feeder.swap(Feed(1, "c.webm", 0.0, False, False), math.inf)
        feeder.cue(1, INSIDE / RATE)
        deck.switch(1, INSIDE / RATE)
        assert polls.until(partial(heard, deck, taken))
    assert np.concatenate(taken).tolist() == played
