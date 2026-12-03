from ritmelli.features.autoplay.on_similar_found import similar_found
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import (
    FindAlbumTrack,
    FindSimilar,
    Hit,
    Similar,
    SimilarFound,
)

ASKED = FindSimilar("youtube:seed0000000", 50, 60.0, 600.0, lane="autoplay.similar")
ADDED = "2026-01-01T00:00:00+00:00"
RECORD = Record("r1", "One", 200.0, "onshelf0000", None, None, ADDED)
MINE = Entry("q1", "shelf:r1", "One")
TAIL = (
    Entry("q2", "mock:two", "Two", similar=True),
    Entry("q3", "mock:three", "Three", similar=True),
    Entry("q4", "mock:four", "Four", similar=True),
)
VIDEOS = ("onshelf0000", "refused0000", "played00000", "fits0000001", "fits0000002")


def similar(video: str, kind: str | None = "song", /) -> Similar:
    return Similar(Hit(f"youtube:{video}", video, 200.0, "Channel", None), kind)


def entry(qid: str, video: str, /) -> Entry:
    return Entry(qid, f"youtube:{video}", video, 200.0, "Channel", similar=True)


FOUND = SimilarFound(ASKED, tuple(map(similar, (*VIDEOS, "past0000003"))))


def test_only_the_room_left_in_the_queue_of_now_goes_in_and_no_left_out_one() -> None:
    played = ("youtube:played00000",)
    queue = QueueState(items=(MINE, *TAIL), played=played, next_qid=5)
    autoplay = AutoplayState(refused=("youtube:refused0000",))
    start = State().put(LibraryState(shelf=(RECORD,))).put(autoplay).put(queue)
    added = (entry("q5", "fits0000001"), entry("q6", "fits0000002"))
    filled = QueueState(items=(MINE, *TAIL, *added), played=played, next_qid=7)
    assert similar_found(start, FOUND) == Outcome(start.put(filled))
    deck = start.put(PlaybackState(Track("youtube:fits0000001", "One"), "loading"))
    later = (entry("q5", "fits0000002"), entry("q6", "past0000003"))
    after = QueueState(items=(MINE, *TAIL, *later), played=played, next_qid=7)
    assert similar_found(deck, FOUND) == Outcome(deck.put(after))


def test_each_entry_that_came_as_no_song_asks_for_its_album_track() -> None:
    clip, upload, mix = (
        similar("clip0000001", "video"),
        similar("upload00001", "upload"),
        similar("mix00000001", None),
    )
    fits = (clip, similar("song0000001"), upload, mix)
    tracks = (similar("refused0000", "video"), *fits, similar("past0000003", "video"))
    autoplay = AutoplayState(refused=("youtube:refused0000",))
    start = State().put(autoplay).put(QueueState(items=(TAIL[0],), next_qid=5))
    added = (
        entry("q5", "clip0000001"),
        entry("q6", "song0000001"),
        entry("q7", "upload00001"),
        entry("q8", "mix00000001"),
    )
    filled = QueueState(items=(TAIL[0], *added), next_qid=9)
    asked = (
        FindAlbumTrack(clip.hit, "video"),
        FindAlbumTrack(upload.hit, "upload"),
        FindAlbumTrack(mix.hit, None),
    )
    found = SimilarFound(ASKED, tracks)
    assert similar_found(start, found) == Outcome(start.put(filled), effects=asked)


def test_with_autoplay_off_the_answer_does_not_go_in() -> None:
    start = State().put(AutoplayState(on=False))
    assert similar_found(start, FOUND) == Outcome(start)
