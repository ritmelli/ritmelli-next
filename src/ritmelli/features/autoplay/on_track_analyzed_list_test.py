from dataclasses import replace

from ritmelli.features.autoplay.on_album_track_found import swap_for_album_track
from ritmelli.features.autoplay.on_track_analyzed import track_analyzed
from ritmelli.features.autoplay.on_track_analyzed_test import ANALYZE, BEFORE, BOTH
from ritmelli.features.autoplay.ops.swap import swapped
from ritmelli.features.autoplay.state import AutoplayState, VideoAlbumTrack, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, Result, State
from ritmelli.ports.analysis.effects import TrackAnalyzed
from ritmelli.sources.effects import (
    AlbumTrack,
    AlbumTrackFound,
    FindAlbumTrack,
    Hit,
    Similar,
)


def listed(name: str, length: float | None, kind: str = "song", /) -> Similar:
    return Similar(Hit(f"youtube:{name:0>11}", name, length, None, name), kind)


def entry(qid: str, each: Similar, /) -> Entry:
    hit = each.hit
    return Entry(qid, hit.ref, hit.title, hit.duration, thumb=hit.thumb, similar=True)


def ordered(start: State, /) -> Outcome[Result]:
    return track_analyzed(start, TrackAnalyzed(ANALYZE, None, 121.0, 121.0))


def titles(state: State, /) -> str:
    return "".join(each.title for each in state[QueueState].items)


def test_a_measure_brings_in_the_one_that_fits_from_the_next_hour_of_the_list() -> None:
    bpms = (140.0, 141.0, 142.0, 143.0, 144.0, 121.0, 120.5, *[150.0] * 13)
    under = (None, 600.0, 600.0, 600.0, 600.0, 1199.0, *[600.0] * 14)
    cases = (([600.0] * 20, True, 0), ([720.0] * 20, True, 0), (under, True, 0))
    qids, after = ("q0", "q1", "q2", "q3", "q4"), list[tuple[str, bool]]()
    for lengths, on, pin in (*cases, ([600.0] * 20, False, 0), ([600.0] * 20, True, 1)):
        kinds = ("video" if n in (0, 5) else "song" for n in range(20))
        found = tuple(map(listed, map(str, range(20)), lengths, kinds))
        pairs = zip(found, bpms, strict=True)
        tempos = (VideoTempo(each.hit.ref, Tempo(bpm, bpm)) for each, bpm in pairs)
        autoplay = AutoplayState(
            on,
            found=found,
            analyzed=(*BEFORE, *tempos),
            looking_up=(found[0].hit.ref,),
        )
        first, *rest = map(entry, qids, found)
        items = (replace(first, pinned=bool(pin)), *rest)
        queue = QueueState(items, shuffle=True, built_order=qids, next_qid=5)
        done = ordered(BOTH.put(queue).put(autoplay))
        asked = done.effects[1:] == (FindAlbumTrack(found[5].hit, "video"),)
        after.append((titles(done.state), asked))
        assert len(done.state[QueueState].built_order) == 5
        back = ordered(done.state.put(PlaybackState(Track("youtube:deck0000002", "D"))))
        assert titles(back.state) == "01234"
    kept = ("01234", False)
    assert after == [("50123", True), kept, ("65012", True), kept, ("01234", True)]


def test_an_album_track_that_left_comes_back_in_the_place_of_its_clip() -> None:
    album = AlbumTrack("youtube:album000001", "Song", "Artist", None, 600.0)
    clip = listed("clip", 600.0, "video")
    found = (clip, *(listed(str(n), 600.0) for n in range(1, 6)))
    bpms = {each.hit.ref: 120.0 + n for n, each in enumerate(found) if n}
    bpms |= {album.ref: 150.0, "youtube:deck0000002": 150.0}
    analyzed = (*BEFORE, *(VideoTempo(r, Tempo(b, b)) for r, b in bpms.items()))
    items = tuple(map(entry, ("q0", "q1", "q2"), found))
    start = BOTH.put(QueueState(items, next_qid=3))
    start = start.put(AutoplayState(found=found, analyzed=analyzed))
    lookup = AlbumTrackFound(FindAlbumTrack(clip.hit, "video"), album)
    left = swap_for_album_track(start, lookup).state
    back = ordered(left.put(PlaybackState(Track("youtube:deck0000002", "D")))).state
    assert (titles(left), titles(back)) == ("12345", "Song1234")


def test_a_clip_whose_lookup_failed_comes_back_from_the_list_and_is_not_asked() -> None:
    clip = listed("clip", 600.0, "video")
    analyzed = (*BEFORE, VideoTempo(clip.hit.ref, Tempo(121.0, 121.0)))
    autoplay = AutoplayState(found=(clip,), analyzed=analyzed, failed_lookups=(clip,))
    back = ordered(BOTH.put(QueueState()).put(autoplay))
    assert (titles(back.state), back.effects[1:]) == ("clip", ())


def test_each_entry_of_the_queue_takes_the_place_of_its_video_in_the_list() -> None:
    kinds = {"s0": "song", "c1": "video", "c2": "video", "s3": "song"}
    found = tuple(listed(name, 200.0, kind) for name, kind in kinds.items())
    albums = [
        AlbumTrack(f"youtube:album00000{n}", f"a{n}", None, None, 200.0) for n in "12"
    ]
    clips = [each.hit.ref for each in found[1:3]]
    looked_up = tuple(map(VideoAlbumTrack, clips, albums))
    items = (swapped(State(), entry("q1", found[1]), albums[0]), entry("q2", found[2]))
    queue = QueueState(items, played=(albums[1].ref,), next_qid=3)
    autoplay = AutoplayState(found=found, looked_up=looked_up)
    after = ordered(BOTH.put(queue).put(autoplay)).state[QueueState].items
    pairs = [(each.title, each.thumb) for each in after]
    assert pairs == [("s0", "s0"), ("a1", "c1"), ("c2", "c2"), ("s3", "s3")]
