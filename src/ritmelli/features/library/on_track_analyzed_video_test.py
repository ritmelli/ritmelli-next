from dataclasses import replace

from ritmelli.features.autoplay.ops.unmeasured import unmeasured
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.delete import Delete
from ritmelli.features.library.on_track_analyzed import track_analyzed
from ritmelli.features.library.on_track_analyzed_test import ON_AIR, ONE, ROW, TWO
from ritmelli.features.library.state import LibraryState
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.ports.analysis.effects import AnalyzeTrack, TrackAnalyzed
from ritmelli.storage.effects import FindAudio, SaveShelf, SaveTempos


def test_the_tempo_of_its_video_goes_to_the_map_once_and_outlives_the_record() -> None:
    seen = replace(ONE, youtube_id="video000001")
    library = LibraryState(shelf=(TWO, seen), analyzing="r1", listen_ref="shelf:r2")
    start = ON_AIR.put(replace(library, listen_left=180.0)).put(AutoplayState())
    asked = AnalyzeTrack("r1", "memory:shelf:r1", lane="library.analyze")
    done = track_analyzed(start, TrackAnalyzed(asked, -9.5, 98.0, 100.0))
    shelf = (TWO, replace(seen, lufs=-9.5, tempo=ROW.tempo))
    find = FindAudio("r2", lane="library.analyze")
    saved = (SaveShelf(shelf), find, SaveTempos((ROW,)))
    assert (done.state[AutoplayState].analyzed, done.effects) == ((ROW,), saved)
    left = Delete("r1").apply(done.state).state
    similar = Entry("q1", ROW.ref, "One", 200.0, similar=True)
    assert unmeasured(left.put(QueueState(items=(similar,)))) == {}
