from ritmelli.features.autoplay.on_album_tracks_asked import album_tracks_asked
from ritmelli.features.autoplay.ops.ask_album_tracks import ask_album_tracks
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import FindAlbumTrack, Hit, Similar

CLIP = FindAlbumTrack(Hit("youtube:clip0000001", "Clip", 200.0, None, None), "video")
OTHER = Similar(Hit("youtube:clip0000002", "Other", 200.0, None, None), "video")
BUSY = "youtube:busy0000001"


def test_an_order_that_brings_no_clip_asks_autoplay_for_nothing() -> None:
    assert ask_album_tracks(Outcome(State())) == ()


def test_the_lookups_of_an_order_elsewhere_go_out_from_autoplay() -> None:
    listed = Similar(CLIP.hit, "video")
    start = State().put(AutoplayState(found=(listed,), looking_up=(BUSY, CLIP.hit.ref)))
    asked = ask_album_tracks(Outcome(start, effects=(CLIP,)))
    assert [album_tracks_asked(start, each) for each in asked] == [
        Outcome(start, effects=(CLIP,))
    ]


def test_a_stale_lookup_leaves_looking_up_and_fills_from_the_state_of_now() -> None:
    [asked] = ask_album_tracks(Outcome(State(), effects=(CLIP,)))
    off = State().put(AutoplayState(on=False, looking_up=(BUSY, CLIP.hit.ref)))
    assert album_tracks_asked(off, asked) == Outcome(
        State().put(AutoplayState(on=False, looking_up=(BUSY,)))
    )
    moved = State().put(AutoplayState(found=(OTHER,), looking_up=(BUSY, CLIP.hit.ref)))
    assert album_tracks_asked(moved, asked) == Outcome(
        State().put(AutoplayState(found=(OTHER,), looking_up=(BUSY, OTHER.hit.ref))),
        effects=(FindAlbumTrack(OTHER.hit, "video"),),
    )
