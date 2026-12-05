import pytest

from ritmelli.features.library.ops.listened import listened
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import State

TIMED = Record("r1", "One", 200.0, None, None, None, "2000-01-01T00:00:00")
UNTIMED = Record("r2", "Two", None, None, None, None, "2000-01-01T00:00:00")


@pytest.mark.parametrize(
    ("deck", "listen_ref", "left", "found"),
    [
        ("shelf:r1", "shelf:r1", 200.0, TIMED),
        ("shelf:r2", "shelf:r2", 0.0, UNTIMED),
        ("shelf:r1", "shelf:r1", 30.0, None),
        ("shelf:r1", "shelf:r1", 0.5, None),
        ("shelf:r1", "shelf:r2", 200.0, None),
        ("youtube:ccccccccccc", "youtube:ccccccccccc", 200.0, None),
    ],
)
def test_the_record_on_the_deck_counts_once_its_listen_is_behind_it(
    deck: str, listen_ref: str, left: float, found: Record | None
) -> None:
    library = LibraryState(
        shelf=(TIMED, UNTIMED), listen_ref=listen_ref, listen_left=left
    )
    playing = PlaybackState(Track(deck, "Deck"), "playing")
    assert listened(State().put(playing).put(library)) == found
