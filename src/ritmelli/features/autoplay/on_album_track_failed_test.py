from ritmelli.features.autoplay.on_album_track_failed import album_lookup_failed
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import (
    AlbumTrackFailed,
    FindAlbumTrack,
    Hit,
    Resolve,
    Similar,
)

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


def test_a_failed_lookup_once_the_measures_ended_measures_the_clip() -> None:
    clip = Entry("q1", CLIP.ref, "Clip", 275.0, similar=True, kind="video")
    deck = PlaybackState(Track("mock:deck", "Deck"), "playing")
    start = State().put(deck).put(QueueState(items=(clip,)))
    start = start.put(AutoplayState(settled=True))
    failed = AlbumTrackFailed(FindAlbumTrack(CLIP, "video"), "no answer")
    after = AutoplayState(
        analyzing=clip.ref,
        analyzing_duration=275.0,
        failed_lookups=(Similar(CLIP, "video"),),
        settled=True,
    )
    resolve = Resolve(clip.ref, lane="autoplay.tempo")
    assert album_lookup_failed(start, failed) == Outcome(
        start.put(after), effects=(Wait(600.0), resolve)
    )


def test_a_failed_lookup_frees_its_place_and_picks_the_next_when_on() -> None:
    clips = tuple(
        Similar(Hit(f"youtube:next000000{n}", "Next", 200.0, None, None), "video")
        for n in range(6)
    )
    out = (CLIP.ref, *(each.hit.ref for each in clips[:4]))
    failed = AlbumTrackFailed(FindAlbumTrack(CLIP, "video"), "no network")
    on = State().put(AutoplayState(found=clips, looking_up=out))
    done = album_lookup_failed(on, failed)
    assert done.effects == (Wait(600.0), FindAlbumTrack(clips[4].hit, "video"))
    assert done.state[AutoplayState].looking_up == (*out[1:], clips[4].hit.ref)
    off = State().put(AutoplayState(on=False, found=clips, looking_up=out))
    stopped = album_lookup_failed(off, failed)
    assert (stopped.effects, stopped.state[AutoplayState].looking_up) == (
        (Wait(600.0),),
        out[1:],
    )
