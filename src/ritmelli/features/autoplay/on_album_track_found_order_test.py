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


def test_the_album_track_found_brings_a_clip_of_the_list_and_asks_its_own() -> None:
    clips = tuple(
        Similar(Hit(f"youtube:clip000000{n}", "Clip", 200.0, None, None), "video")
        for n in range(2, 7)
    )
    start = State().put(QueueState(items=(VIDEO, OTHER), next_qid=4))
    done = swap_for_album_track(start.put(AutoplayState(found=clips)), found(COVER))
    asked = tuple(FindAlbumTrack(each.hit, "video") for each in clips[:3])
    assert done.effects[1:] == asked


def test_a_second_answer_for_a_video_replaces_its_row() -> None:
    start = State().put(QueueState(items=(VIDEO, OTHER)))
    first = swap_for_album_track(start, AlbumTrackFound(ASKED, None)).state
    done = swap_for_album_track(first, found(COVER)).state
    rows = (VideoAlbumTrack(VIDEO.ref, found(COVER).track),)
    assert done[AutoplayState].looked_up == rows
