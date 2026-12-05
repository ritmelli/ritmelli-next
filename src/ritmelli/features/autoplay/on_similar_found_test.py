import ritmelli.features
from ritmelli.features.autoplay.on_similar_found import similar_found
from ritmelli.features.autoplay.state import AutoplayState, VideoAlbumTrack, VideoTempo
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import NextChanged
from ritmelli.kernel import Outcome, State
from ritmelli.kernel.command import discover
from ritmelli.sources.effects import (
    AlbumTrack,
    AlbumTrackFailed,
    AlbumTrackFound,
    FindAlbumTrack,
    FindSimilar,
    Hit,
    Resolve,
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
    clip = similar("clip0000001", "video")
    tracks = (clip, similar("song0000001"), similar("past0000003", "video"))
    start = State().put(QueueState(items=TAIL, next_qid=5))
    added = (entry("q5", "clip0000001"), entry("q6", "song0000001"))
    filled = QueueState(items=(*TAIL, *added), next_qid=7)
    asked = (FindAlbumTrack(clip.hit, "video"),)
    found = SimilarFound(ASKED, tracks)
    assert similar_found(start, found) == Outcome(start.put(filled), effects=asked)


def test_a_video_looked_up_before_takes_its_answer_and_only_a_new_one_asks() -> None:
    album = AlbumTrack("youtube:album000001", "Song", "Artist", None, 238.0)
    looked_up = (
        VideoAlbumTrack("youtube:clip0000001", album),
        VideoAlbumTrack("youtube:clip0000002", None),
    )
    clips = ("clip0000001", "clip0000002", "clip0000003")
    tracks = tuple(similar(video, "video") for video in clips)
    start = (
        State()
        .put(QueueState(items=TAIL[:1], next_qid=5))
        .put(AutoplayState(looked_up=looked_up))
    )
    swapped = Entry("q5", album.ref, "Song", 238.0, "Artist", similar=True)
    added = (swapped, entry("q6", clips[1]), entry("q7", clips[2]))
    filled = QueueState(items=(TAIL[0], *added), next_qid=8)
    autoplay = AutoplayState(refused=("youtube:clip0000001",), looked_up=looked_up)
    asked = (FindAlbumTrack(tracks[2].hit, "video"),)
    after = start.put(filled).put(autoplay)
    found = SimilarFound(ASKED, tracks)
    assert similar_found(start, found) == Outcome(after, effects=asked)


def test_a_failed_search_for_the_album_track_is_not_kept_as_looked_up() -> None:
    reactions = discover(ritmelli.features).reactions
    asked = FindAlbumTrack(similar("clip0000001", "video").hit, "video")
    failed = AlbumTrackFailed(asked, "down")
    left = reactions["autoplay", AlbumTrackFailed](State(), failed).state
    found = ("autoplay", AlbumTrackFound) in reactions
    assert (found, left[AutoplayState].looked_up) == (True, ())


def test_after_the_measures_a_song_is_measured_and_a_clip_waits_its_album() -> None:
    deck = PlaybackState(Track("mock:deck", "Deck"), "playing")
    queue = QueueState(items=(MINE,), next_qid=5)
    start = State().put(deck).put(queue).put(AutoplayState(settled=True))
    added = entry("q5", "fits0000001")
    filled = start.put(QueueState(items=(MINE, added), next_qid=6))
    after = filled.put(AutoplayState(analyzing=added.ref, settled=True))
    found = SimilarFound(ASKED, (similar("fits0000001"),))
    resolve = Resolve(added.ref, lane="autoplay.tempo")
    assert similar_found(start, found) == Outcome(after, effects=(resolve,))
    clip = similar("fits0000001", "video")
    asked = (FindAlbumTrack(clip.hit, "video"),)
    clips = SimilarFound(ASKED, (clip,))
    assert similar_found(start, clips) == Outcome(filled, effects=asked)


def test_the_similar_tracks_measured_before_go_in_by_tempo() -> None:
    deck = PlaybackState(Track("youtube:deck0000001", "Deck"), "playing")
    bpms = {"deck0000001": 100.0, "fits0000001": 140.0, "fits0000002": 101.0}
    analyzed = tuple(
        VideoTempo(f"youtube:{video}", Tempo(bpm, bpm)) for video, bpm in bpms.items()
    )
    start = State().put(deck).put(AutoplayState(analyzed=analyzed))
    found = SimilarFound(ASKED, (similar("fits0000001"), similar("fits0000002")))
    added = (entry("q1", "fits0000002"), entry("q0", "fits0000001"))
    filled = start.put(QueueState(items=added, next_qid=2))
    assert similar_found(start, found) == Outcome(filled, events=(NextChanged(),))


def test_with_autoplay_off_the_answer_does_not_go_in() -> None:
    start = State().put(AutoplayState(on=False))
    assert similar_found(start, FOUND) == Outcome(start)
