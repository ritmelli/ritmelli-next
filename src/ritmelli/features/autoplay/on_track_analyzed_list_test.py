from ritmelli.features.autoplay.on_track_analyzed import track_analyzed
from ritmelli.features.autoplay.on_track_analyzed_test import ANALYZE, BEFORE, BOTH
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, Result, State
from ritmelli.ports.analysis.effects import TrackAnalyzed
from ritmelli.sources.effects import FindAlbumTrack, Hit, Similar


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
    cases = (([600.0] * 20, True), ([720.0] * 20, True), (under, True))
    after: list[tuple[str, bool]] = []
    for lengths, on in (*cases, ([600.0] * 20, False)):
        kinds = ("video" if n in (0, 5) else "song" for n in range(20))
        found = tuple(map(listed, map(str, range(20)), lengths, kinds))
        pairs = zip(found, bpms, strict=True)
        tempos = (VideoTempo(each.hit.ref, Tempo(bpm, bpm)) for each, bpm in pairs)
        autoplay = AutoplayState(on, found=found, analyzed=(*BEFORE, *tempos))
        items = tuple(entry(f"q{n}", each) for n, each in enumerate(found[:5]))
        done = ordered(BOTH.put(QueueState(items=items, next_qid=5)).put(autoplay))
        asked = done.effects == (FindAlbumTrack(found[5].hit, "video"),)
        after.append((titles(done.state), asked))
    expected = [("50123", True), ("01234", False), ("65012", True), ("01234", False)]
    assert after == expected


def test_a_clip_whose_lookup_failed_comes_back_from_the_list_and_is_not_asked() -> None:
    clip = listed("clip", 600.0, "video")
    analyzed = (*BEFORE, VideoTempo(clip.hit.ref, Tempo(121.0, 121.0)))
    autoplay = AutoplayState(found=(clip,), analyzed=analyzed, failed_lookups=(clip,))
    back = ordered(BOTH.put(QueueState()).put(autoplay))
    assert (titles(back.state), back.effects) == ("clip", ())
