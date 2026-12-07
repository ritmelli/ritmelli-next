from ritmelli.features.autoplay.on_album_tracks_asked import album_tracks_asked
from ritmelli.features.autoplay.ops.ask_album_tracks import ask_album_tracks
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import FindAlbumTrack, Hit

CLIP = FindAlbumTrack(Hit("youtube:clip0000001", "Clip", 200.0, None, None), "video")


def test_an_order_that_brings_no_clip_asks_autoplay_for_nothing() -> None:
    assert ask_album_tracks(Outcome(State())) == ()


def test_the_lookups_of_an_order_elsewhere_go_out_from_autoplay() -> None:
    asked = ask_album_tracks(Outcome(State(), effects=(CLIP,)))
    assert [album_tracks_asked(State(), each).effects for each in asked] == [(CLIP,)]
