from dataclasses import replace

from ritmelli.features.library.edit import Edit
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, Rejected, Result, State
from ritmelli.storage.effects import SaveShelf
from ritmelli.testing import run

ONE = Record("r1", "One", 200.0, "aaaaaaaaaaa", None, None, "2000-01-01T00:00:00")
TWO = Record("r2", "Two", 12.0, None, None, None, "2000-01-01T00:00:00")
LIBRARY = LibraryState(shelf=(ONE, TWO), unread=("library/library.json",))
PLAYING = PlaybackState(Track("shelf:r2", "Two"), "playing")
START = State().put(LIBRARY).put(PLAYING)


def test_a_new_title_renames_the_record_and_the_deck_that_plays_it_and_saves() -> None:
    shelf = (ONE, replace(TWO, title="Deux"))
    deck = replace(PLAYING, track=Track("shelf:r2", "Deux"))
    assert run(START, Edit("r2", "Deux")) == Outcome(
        State().put(replace(LIBRARY, shelf=shelf)).put(deck),
        effects=(SaveShelf(shelf),),
    )


def test_a_blank_title_keeps_the_name_and_quick_puts_it_in_the_quick_sounds() -> None:
    shelf = (ONE, replace(TWO, quick=True))
    saved = START.put(replace(LIBRARY, shelf=shelf))
    edited: Outcome[Result] = Outcome(saved, effects=(SaveShelf(shelf),))
    assert run(START, Edit("r2", "  ", True)) == edited
    assert run(START, Edit("r2", quick=True)) == edited


def test_a_record_off_the_shelf_or_a_shelf_file_that_did_not_open_refuses() -> None:
    unread = ("library/library.json", "library/shelf.json")
    blocked = START.put(replace(LIBRARY, unread=unread))
    assert run(START, Edit("r3", "Three")) == Outcome(
        START, rejected=Rejected("library.missing")
    )
    assert run(blocked, Edit("r2", "Deux")) == Outcome(
        blocked, rejected=Rejected("library.read_only")
    )
