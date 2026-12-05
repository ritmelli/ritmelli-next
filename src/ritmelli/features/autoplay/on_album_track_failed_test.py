from ritmelli.features.autoplay.on_album_track_failed import album_lookup_failed
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import AlbumTrackFailed, FindAlbumTrack, Hit, Similar

EARLIER = Similar(
    Hit("youtube:earlier0001", "Earlier", 200.0, "Channel", None), "video"
)
CLIP = Hit("youtube:clip0000001", "Artist - Song", 275.0, "Someone", None)


def test_a_failed_lookup_keeps_its_kind_after_the_earlier_ones_for_600_s() -> None:
    start = State().put(AutoplayState(failed_lookups=(EARLIER,)))
    failed = AlbumTrackFailed(FindAlbumTrack(CLIP, "upload"), "no network")
    kept = AutoplayState(failed_lookups=(EARLIER, Similar(CLIP, "upload")))
    assert album_lookup_failed(start, failed) == Outcome(
        start.put(kept), effects=(Wait(600.0),)
    )


def test_a_second_failed_lookup_of_a_clip_already_waiting_adds_nothing() -> None:
    start = State().put(AutoplayState(failed_lookups=(Similar(CLIP, "video"),)))
    failed = AlbumTrackFailed(FindAlbumTrack(CLIP, "video"), "no network")
    assert album_lookup_failed(start, failed) == Outcome(start)
