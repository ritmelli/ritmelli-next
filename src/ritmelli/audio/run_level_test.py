import pytest

from ritmelli.audio import run
from ritmelli.audio.effects import (
    DeckEnded,
    DeckStarted,
    LoadDeck,
    LoudnessMeasured,
    SeekDeck,
    SetAutoLevel,
)
from ritmelli.audio.feeder import Feed
from ritmelli.audio.messages import (
    BLOCK,
    RATE,
    AutoGain,
    DeckGain,
    Load,
    Loop,
    Measured,
)
from ritmelli.audio.run_deck_cases_test import Bench
from ritmelli.audio.run_test import attached
from ritmelli.audio.run_test import detached as detached

QUIET = LoadDeck("https://quiet", 0.0, False, -20.0)
LOUD = LoadDeck("https://loud", 0.0, False, -5.0)
NEW = LoadDeck("https://new", 0.0, False, None)


def test_a_known_loudness_aims_the_deck_and_a_stream_with_none_is_measured() -> None:
    sound, posted = attached()
    run.load_deck(QUIET, posted.append)
    run.load_deck(NEW, posted.append)
    run.load_deck(LoadDeck("c.webm", 5.0, True, -8.0), posted.append)
    assert sound.calls == [
        Feed(
            generation=1,
            stream="https://quiet",
            seconds=0.0,
            measure=False,
            repeat=False,
        ),
        Load(token=1, deck=0, generation=1, seconds=0.0),
        Loop(on=False),
        DeckGain(deck=0, db=9.0),
        Feed(
            generation=2, stream="https://new", seconds=0.0, measure=True, repeat=False
        ),
        Load(token=2, deck=0, generation=2, seconds=0.0),
        Loop(on=False),
        Feed(generation=3, stream="c.webm", seconds=5.0, measure=False, repeat=True),
        Load(token=3, deck=0, generation=3, seconds=5.0),
        Loop(on=True),
        DeckGain(deck=0, db=-3.0),
    ]


def test_set_auto_level_sends_each_value_from_each_state() -> None:
    sound, posted = attached()
    for on in (True, False, False, True, True):
        run.set_auto_level(SetAutoLevel(on), posted.append)
    assert sound.calls == [
        AutoGain(on=True),
        AutoGain(on=False),
        AutoGain(on=False),
        AutoGain(on=True),
        AutoGain(on=True),
    ]
    assert posted == []


def test_a_late_measure_of_the_first_track_moves_neither_gain_nor_events() -> None:
    bench = Bench()
    run.load_deck(QUIET, bench.posted.append)
    bench.turn()
    quiet = bench.turn(0.25)
    run.load_deck(LOUD, bench.posted.append)
    bench.turn()
    loud = bench.turn(0.25)
    bench.parts.deck.measured(1, -30.0, 9.0, False)
    run.on_event(Measured(token=1, lufs=-20.5, whole=True))
    late = bench.turn(0.25)
    bench.parts.deck.measured(2, -5.5, -5.5, True)
    bench.turn(0.25)
    lifted, lowered = 0.25 * 10 ** (9 / 20), 0.25 * 10 ** (-6 / 20)
    assert (quiet, loud, late) == pytest.approx((lifted, lowered, lowered))
    assert bench.posted == [
        DeckStarted(QUIET, BLOCK, 0.0),
        DeckStarted(LOUD, 3 * BLOCK, 0.0),
        LoudnessMeasured(LOUD, -5.5),
    ]


def test_a_whole_measure_in_the_block_of_the_end_comes_out_before_the_end() -> None:
    bench = Bench()
    run.load_deck(NEW, bench.posted.append)
    bench.turn()
    bench.turn(0.25)
    bench.parts.deck.measured(1, -14.0, 3.0, True)
    bench.parts.deck.end(1, BLOCK)
    bench.turn()
    assert bench.posted == [
        DeckStarted(NEW, BLOCK, 0.0),
        LoudnessMeasured(NEW, -14.0),
        DeckEnded(NEW, 2 * BLOCK, BLOCK / RATE),
    ]


def test_a_seek_measures_as_its_load_did_until_the_load_is_measured_whole() -> None:
    sound, posted = attached()
    run.load_deck(NEW, posted.append)
    run.seek_deck(SeekDeck(60.0), posted.append)
    run.on_event(Measured(token=1, lufs=-13.0, whole=False))
    run.seek_deck(SeekDeck(0.0), posted.append)
    run.on_event(Measured(token=1, lufs=-14.0, whole=True))
    run.seek_deck(SeekDeck(80.0), posted.append)
    run.load_deck(QUIET, posted.append)
    run.seek_deck(SeekDeck(90.0), posted.append)
    run.load_deck(NEW, posted.append)
    run.seek_deck(SeekDeck(100.0), posted.append)
    fed = [
        (feed.seconds, feed.measure) for feed in sound.calls if isinstance(feed, Feed)
    ]
    assert fed == [
        (0.0, True),
        (60.0, True),
        (0.0, True),
        (80.0, False),
        (0.0, False),
        (90.0, False),
        (0.0, True),
        (100.0, True),
    ]
    assert posted == [LoudnessMeasured(NEW, -14.0)]
