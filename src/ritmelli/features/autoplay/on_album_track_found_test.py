from dataclasses import replace

import pytest

from ritmelli.features.autoplay.on_album_track_found import swap_for_album_track
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import AlbumTrack, AlbumTrackFound, FindAlbumTrack, Hit

CLIP = "youtube:clip0000001"
TITLE = "Artist - Song (Official Video)"
THUMB = "https://i.ytimg.com/vi/clip0000001/mqdefault.jpg"
COVER = "https://lh3.googleusercontent.com/album=w544-h544"
ALBUM = "youtube:album000001"
CHOSEN = Entry("q1", CLIP, TITLE, 275.0, "ArtistVEVO", THUMB)
OTHER = Entry("q2", "youtube:other000001", "Other", 200.0, "Channel", similar=True)
VIDEO = Entry("q3", CLIP, TITLE, 275.0, "ArtistVEVO", THUMB, similar=True, pinned=True)
LAST = Entry("q4", "youtube:last0000001", "Last", 200.0, "Channel", similar=True)
QUEUE = QueueState(items=(CHOSEN, OTHER, VIDEO, LAST), next_qid=5)
ASKED = FindAlbumTrack(Hit(CLIP, TITLE, 275.0, "ArtistVEVO", THUMB), "video")
PLAYED = State().put(replace(QUEUE, played=(ALBUM,)))
GONE = replace(QUEUE, items=(CHOSEN, OTHER, LAST))
ON_DECK = State().put(GONE).put(PlaybackState(Track(CLIP, TITLE), "playing"))


def found(cover: str | None, /) -> AlbumTrackFound:
    return AlbumTrackFound(ASKED, AlbumTrack(ALBUM, "Song", "Artist", cover, 238.0))


@pytest.mark.parametrize(("cover", "thumb"), [(COVER, COVER), (None, THUMB)])
def test_the_album_track_takes_the_place_of_the_similar_video_and_keeps_its_qid(
    cover: str | None, thumb: str
) -> None:
    start = State().put(QUEUE)
    album = Entry(
        "q3", ALBUM, "Song", 238.0, "Artist", thumb, similar=True, pinned=True
    )
    swapped = replace(QUEUE, items=(CHOSEN, OTHER, album, LAST))
    assert swap_for_album_track(start, found(cover)) == Outcome(start.put(swapped))


@pytest.mark.parametrize(
    ("start", "event"),
    [
        (State().put(QUEUE), AlbumTrackFound(ASKED, None)),
        (PLAYED, found(COVER)),
        (ON_DECK, found(COVER)),
    ],
)
def test_no_album_track_one_that_played_or_an_entry_gone_to_the_deck_changes_nothing(
    start: State, event: AlbumTrackFound
) -> None:
    assert swap_for_album_track(start, event) == Outcome(start)
