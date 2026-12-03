from dataclasses import replace

import pytest

from ritmelli.features.library.on_album_track_found import album_track_found
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import AlbumTrack, AlbumTrackFound, FindAlbumTrack, Hit
from ritmelli.storage.effects import SaveShelf

VIDEO = "https://i.ytimg.com/vi/dQw4w9WgXcQ/mqdefault.jpg"
COVER = "https://lh3.googleusercontent.com/album=w544-h544"
ONE = Record("r1", "One", 200.0, "aaaaaaaaaaa", None, None, "2000-01-01T00:00:00")
TWO = Record(
    "r2", "Two (Video)", 215.0, "dQw4w9WgXcQ", VIDEO, "Band", "2000-01-01T00:00:00"
)
ASKED = FindAlbumTrack(
    Hit("youtube:dQw4w9WgXcQ", TWO.title, 215.0, "Band", VIDEO), None
)
START = State().put(LibraryState(shelf=(ONE, TWO)))
STEP = Wait(2.0, lane="library.covers")


def _album(cover: str | None) -> AlbumTrackFound:
    return AlbumTrackFound(
        ASKED, AlbumTrack("youtube:bbbbbbbbbbb", "Two", "Singer", cover, 212.0)
    )


@pytest.mark.parametrize(
    ("cover", "looked"),
    [
        (COVER, replace(TWO, thumb=COVER, video_thumb=VIDEO)),
        (None, TWO),
    ],
)
def test_an_album_track_names_the_record_and_its_cover_if_any_becomes_the_thumb(
    cover: str | None, looked: Record
) -> None:
    named = replace(looked, album_title="Two", album_artist="Singer")
    shelf = (ONE, replace(named, cover_looked_up=True))
    assert album_track_found(START, _album(cover)) == Outcome(
        START.put(LibraryState(shelf=shelf)), effects=(SaveShelf(shelf), STEP)
    )


def test_no_album_track_only_marks_the_record_as_looked_up() -> None:
    shelf = (ONE, replace(TWO, cover_looked_up=True))
    assert album_track_found(START, AlbumTrackFound(ASKED, None)) == Outcome(
        START.put(LibraryState(shelf=shelf)), effects=(SaveShelf(shelf), STEP)
    )


def test_a_record_that_left_the_shelf_during_the_lookup_stays_out() -> None:
    start = State().put(LibraryState(shelf=(ONE,)))
    assert album_track_found(start, _album(COVER)) == Outcome(start, effects=(STEP,))
