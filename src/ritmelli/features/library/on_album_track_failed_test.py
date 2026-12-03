from ritmelli.features.library.on_album_track_failed import album_track_failed
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import AlbumTrackFailed, FindAlbumTrack, Hit


def test_a_failed_lookup_tries_again_after_60_s() -> None:
    asked = FindAlbumTrack(Hit("youtube:aaaaaaaaaaa", "One", 200.0, None, None), None)
    assert album_track_failed(State(), AlbumTrackFailed(asked, "no answer")) == Outcome(
        State(), effects=(Wait(60.0, lane="library.covers"),)
    )
