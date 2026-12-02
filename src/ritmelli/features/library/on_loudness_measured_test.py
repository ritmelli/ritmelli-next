from dataclasses import replace

import pytest

from ritmelli.audio.effects import LoadDeck, LoudnessMeasured
from ritmelli.features.library.on_loudness_measured import loudness_measured
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import SaveShelf

ONE = Record("r1", "One", 200.0, None, None, None, "2000-01-01T00:00:00")
TWO = Record("r2", "Two", 180.0, "dQw4w9WgXcQ", None, None, "2000-01-01T00:00:00")
MEASURED = LoudnessMeasured(LoadDeck("https://example.com/a", 0.0, False, None), -14.2)
OFF_THE_SHELF = PlaybackState(Track("youtube:aaaaaaaaaaa", "Other"), "playing")


def _start(deck: PlaybackState) -> State:
    return State().put(LibraryState(shelf=(ONE, TWO))).put(deck)


@pytest.mark.parametrize(
    ("ref", "shelf"),
    [
        ("shelf:r1", (replace(ONE, lufs=-14.2), TWO)),
        ("youtube:dQw4w9WgXcQ", (ONE, replace(TWO, lufs=-14.2))),
    ],
)
def test_the_record_on_the_deck_keeps_the_measure_and_the_shelf_is_saved(
    ref: str, shelf: tuple[Record, ...]
) -> None:
    start = _start(PlaybackState(Track(ref, "One"), "playing"))
    kept = start.put(LibraryState(shelf=shelf))
    assert loudness_measured(start, MEASURED) == Outcome(
        kept, effects=(SaveShelf(shelf),)
    )


@pytest.mark.parametrize("deck", [OFF_THE_SHELF, PlaybackState()])
def test_a_track_off_the_shelf_or_an_empty_deck_keeps_no_measure(
    deck: PlaybackState,
) -> None:
    start = _start(deck)
    assert loudness_measured(start, MEASURED) == Outcome(start)
