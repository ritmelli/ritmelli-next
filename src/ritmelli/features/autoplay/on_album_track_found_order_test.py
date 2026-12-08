from ritmelli.features.autoplay.on_album_track_found import swap_for_album_track
from ritmelli.features.autoplay.on_album_track_found_test import (
    ALBUM,
    ASKED,
    COVER,
    OTHER,
    VIDEO,
    found,
)
from ritmelli.features.autoplay.state import AutoplayState, VideoAlbumTrack, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import AlbumTrackFound, FindAlbumTrack, Hit, Similar


def test_the_album_track_with_no_tempo_yet_goes_after_the_one_in_reach() -> None:
    deck = PlaybackState(Track("youtube:deck0000001", "Deck"), "playing")
    tempos = (
        VideoTempo("youtube:deck0000001", Tempo(118.0, 120.0)),
        VideoTempo(OTHER.ref, Tempo(122.0, 122.0)),
    )
    start = State().put(deck).put(AutoplayState(analyzed=tempos))
    start = start.put(QueueState(items=(VIDEO, OTHER)))
    after = swap_for_album_track(start, found(COVER)).state[QueueState].items
    assert [(each.qid, each.ref) for each in after] == [
        ("q2", OTHER.ref),
        ("q3", ALBUM),
    ]


def test_the_album_track_found_frees_its_place_and_picks_the_next_in_the_hour() -> None:
    clips = tuple(
        Similar(Hit(f"youtube:clip000000{n}", "Clip", 200.0, None, None), "video")
        for n in range(2, 8)
    )
    out = (VIDEO.ref, *(each.hit.ref for each in clips[:4]))
    start = State().put(QueueState(items=(VIDEO, OTHER), next_qid=4))
    done = swap_for_album_track(
        start.put(AutoplayState(found=clips, looking_up=out)), found(COVER)
    )
    assert done.effects[1:] == (FindAlbumTrack(clips[4].hit, "video"),)
    assert done.state[AutoplayState].looking_up == (*out[1:], clips[4].hit.ref)


def test_an_answer_with_autoplay_off_or_past_the_hour_asks_nothing() -> None:
    songs = tuple(
        Similar(Hit(f"youtube:song000000{n}", "Song", 720.0, None, None), "song")
        for n in range(5)
    )
    clip = Similar(Hit("youtube:clip0000009", "Clip", 200.0, None, None), "video")
    off = AutoplayState(on=False, found=(clip,), looking_up=(VIDEO.ref,))
    past = AutoplayState(found=(*songs, clip), looking_up=(VIDEO.ref,))
    for autoplay in (off, past):
        done = swap_for_album_track(State().put(autoplay), AlbumTrackFound(ASKED, None))
        assert (done.effects[1:], done.state[AutoplayState].looking_up) == ((), ())


def test_a_second_answer_for_a_video_replaces_its_row() -> None:
    first = swap_for_album_track(State(), found(COVER)).state
    done = swap_for_album_track(first, AlbumTrackFound(ASKED, None)).state
    rows = (VideoAlbumTrack(VIDEO.ref, None),)
    assert done[AutoplayState].looked_up == rows
