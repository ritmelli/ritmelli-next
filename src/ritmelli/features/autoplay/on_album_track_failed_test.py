from ritmelli.features.autoplay.on_album_track_failed import album_search_failed
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import AlbumTrackFailed, FindAlbumTrack, Hit, Resolve

VIDEO = "youtube:deck0000001"
CLIP = Entry("q1", "youtube:clip0000001", "Clip", 275.0, similar=True)
ASKED = FindAlbumTrack(Hit(CLIP.ref, CLIP.title, CLIP.duration, None, None), "video")
MEASURED = (VideoTempo(VIDEO, Tempo(128.0, 128.0)),)


def test_a_failed_album_search_once_the_measures_ended_measures_the_clip() -> None:
    deck = PlaybackState(Track(VIDEO, "Deck", 240.0), "playing")
    start = State().put(deck).put(QueueState(items=(CLIP,)))
    start = start.put(AutoplayState(analyzed=MEASURED, settled=True))
    after = AutoplayState(analyzed=MEASURED, analyzing=CLIP.ref, settled=True)
    resolve = Resolve(CLIP.ref, lane="autoplay.tempo")
    failed = AlbumTrackFailed(ASKED, "no answer")
    assert album_search_failed(start, failed) == Outcome(
        start.put(after), effects=(resolve,)
    )
