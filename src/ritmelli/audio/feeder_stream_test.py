import threading
from functools import partial
from typing import override

import pytest

from ritmelli.audio.a_to_b_test import Gate
from ritmelli.audio.core.deck import Deck
from ritmelli.audio.core.deck_test import value
from ritmelli.audio.feeder import Feed, Feeder
from ritmelli.audio.feeder_keep_test import Polls, ended
from ritmelli.audio.feeder_test import Frozen, Tape, Waits, feeding, music, opener
from ritmelli.audio.loudness.meter_test import tone
from ritmelli.audio.loudness_level_test import Measures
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


def test_after_a_whole_measure_on_one_deck_a_guess_on_the_other_is_dropped() -> None:
    measures: dict[str, tuple[float, bool]] = {}
    near, far = Measures(3100), Measures(3100)
    held, loud = Gate(tone(9.0, 0.01), 2), Tape(tone(1.0, 0.5), None)
    again = Tape(tone(1.0, 0.01), None)
    first = Feeder(near, opener(held), 3100, 3100, measures)
    second = Feeder(far, opener(loud, again), 3100, 3100, measures)
    near.switch(1, 0.0)
    far.switch(1, 0.0)
    with feeding(first), feeding(second):
        first.keep(1)
        first.ask(Feed(1, "https://a", 0.0, True, False, "youtube:a"))
        assert held.allow(2)
        second.ask(Feed(1, "https://a?again", 0.0, True, False, "youtube:a"))
        assert loud.closed.wait(1)
        kept = first.kept()
        assert held.allow(850)
        far.switch(2, 0.0)
        second.ask(Feed(2, "https://a", 0.0, True, False, "youtube:a"))
        assert again.closed.wait(1)
        far.whole.clear()
        assert held.allow(901) and held.closed.wait(1) and far.whole.wait(1)
    [(_, lufs, gain, _), *started] = far.measures
    [(_, *heard), (blocks, *own)] = near.measures
    assert kept is not None and kept.lufs == lufs
    assert (heard, blocks) == ([lufs, gain, True], 900)
    assert started == [(0, lufs, gain, True), (100, *own)]


def test_a_whole_measure_aims_the_other_deck_reading_the_same_record() -> None:
    measures: dict[str, tuple[float, bool]] = {}
    on_air, prepared = Measures(3100), Measures(3100)
    loud, quiet = Tape(tone(1.0, 0.5), None), Gate(tone(60.0, 0.01), 850)
    playing = Feeder(on_air, opener(loud), 3100, 3100, measures)
    preparing = Feeder(prepared, opener(quiet), 3100, 3100, measures)
    on_air.switch(1, 0.0)
    with feeding(playing), feeding(preparing):
        preparing.prepare(Feed(1, "https://n?next", 0.0, True, False, "youtube:n"), 850)
        assert quiet.allow(850)
        playing.ask(Feed(1, "https://n", 0.0, True, False, "youtube:n"))
        assert prepared.whole.wait(1)
        kept = preparing.kept()
    [*_, (_, lufs, gain, _)] = on_air.measures
    [(_, _, guess, _), told] = prepared.measures
    assert (guess, told) == (9.0, (0, lufs, gain, True))
    assert kept is not None and kept.lufs == lufs
