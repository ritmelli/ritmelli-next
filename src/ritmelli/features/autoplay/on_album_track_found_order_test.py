from ritmelli.features.autoplay.on_album_track_found import swap_for_album_track
from ritmelli.features.autoplay.on_album_track_found_test import (
    ALBUM,
    COVER,
    OTHER,
    VIDEO,
    found,
)
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State


def test_the_album_track_with_no_tempo_yet_goes_after_the_one_in_reach() -> None:
    deck = PlaybackState(Track("youtube:deck0000001", "Deck"), "playing")
    tempos = (
        VideoTempo("youtube:deck0000001", Tempo(118.0, 120.0)),
        VideoTempo(VIDEO.ref, Tempo(121.0, 121.0)),
        VideoTempo(OTHER.ref, Tempo(122.0, 122.0)),
    )
    start = State().put(deck).put(AutoplayState(analyzed=tempos))
    start = start.put(QueueState(items=(VIDEO, OTHER)))
    after = swap_for_album_track(start, found(COVER)).state[QueueState].items
    assert [(each.qid, each.ref) for each in after] == [
        ("q2", OTHER.ref),
        ("q3", ALBUM),
    ]
