from dataclasses import replace

import pytest

from ritmelli.features.library.on_waited import waited
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.storage.effects import SaveShelf

ONE = Record("r1", "One", 200.0, None, None, None, "2000-01-01T00:00:00")
TWO = Record("r2", "Two", None, None, None, None, "2000-01-01T00:00:00")
LISTEN = LibraryState(shelf=(ONE, TWO), listen_from=10.0, listen_left=30.0)
WAIT = Wait(30.0, lane="library.listen")
LAP = Wait(200.0, lane="library.listen")


def _ended(wait: Wait) -> Waited:
    return Waited(wait, "2026-01-01T00:00:00+00:00")


def _start(deck: PlaybackState, ref: str) -> State:
    return State().put(deck).put(replace(LISTEN, listen_ref=ref))


@pytest.mark.parametrize(
    ("ref", "repeat", "shelf"),
    [
        ("shelf:r1", False, (replace(ONE, plays=1), TWO)),
        ("shelf:r2", True, (ONE, replace(TWO, plays=1))),
    ],
)
def test_the_wait_that_ends_on_the_same_record_playing_counts_one_listen(
    ref: str, repeat: bool, shelf: tuple[Record, ...]
) -> None:
    deck = PlaybackState(Track(ref, "Any"), "playing", repeat=repeat)
    counted = replace(LISTEN, shelf=shelf, listen_ref=ref, listen_from=40.0)
    assert waited(_start(deck, ref), _ended(WAIT)) == Outcome(
        _start(deck, ref).put(replace(counted, listen_left=0.0)),
        effects=(SaveShelf(shelf),),
    )


def test_with_the_repeat_on_each_lap_of_the_record_counts_again() -> None:
    start = _start(
        PlaybackState(Track("shelf:r1", "One"), "playing", repeat=True), "shelf:r1"
    )
    first = waited(start, _ended(WAIT))
    shelf = (replace(ONE, plays=1), TWO)
    lap = replace(
        LISTEN, shelf=shelf, listen_ref="shelf:r1", listen_from=40.0, listen_left=200.0
    )
    assert first == Outcome(start.put(lap), effects=(SaveShelf(shelf), LAP))
    shelf = (replace(ONE, plays=2), TWO)
    assert waited(first.state, _ended(LAP)) == Outcome(
        start.put(replace(lap, shelf=shelf)), effects=(SaveShelf(shelf), LAP)
    )


@pytest.mark.parametrize(
    ("deck", "ref"),
    [
        (PlaybackState(Track("shelf:r1", "One"), "paused"), "shelf:r1"),
        (PlaybackState(Track("shelf:r2", "Two"), "playing"), "shelf:r1"),
        (
            PlaybackState(Track("youtube:ccccccccccc", "Off"), "playing"),
            "youtube:ccccccccccc",
        ),
    ],
)
def test_a_paused_deck_another_record_or_one_off_the_shelf_counts_nothing(
    deck: PlaybackState, ref: str
) -> None:
    start = _start(deck, ref)
    assert waited(start, _ended(WAIT)) == Outcome(start)
