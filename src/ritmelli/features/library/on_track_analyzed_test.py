from dataclasses import replace

import pytest

from ritmelli.features.autoplay.ops.unmeasured import unmeasured
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.delete import Delete
from ritmelli.features.library.on_track_analyzed import track_analyzed
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import AnalyzeTrack, TrackAnalyzed
from ritmelli.storage.effects import DeleteAudio, SaveShelf, SaveTempos

ONE = Record("r1", "One", 200.0, None, None, None, "2000-01-01T00:00:00", lufs=-14.2)
TWO = Record("r2", "Two", 180.0, None, None, None, "2000-01-01T00:00:00")
ANALYZE = AnalyzeTrack("r1", "memory:shelf:r1", lane="library.analyze")
ANALYZING = LibraryState(shelf=(ONE, TWO), analyzed=("r3",), analyzing="r1")
ON_AIR = State().put(PlaybackState(Track("shelf:r2", "Two"), "playing"))


@pytest.mark.parametrize(
    ("answer", "measured"),
    [
        (
            TrackAnalyzed(ANALYZE, -9.5, 98.0, 100.0),
            replace(ONE, lufs=-9.5, tempo=Tempo(98.0, 100.0)),
        ),
        (
            TrackAnalyzed(ANALYZE, None, None, 100.0),
            replace(ONE, tempo=Tempo(None, 100.0)),
        ),
    ],
)
def test_the_answer_goes_to_the_record_asked_with_another_one_on_the_deck(
    answer: TrackAnalyzed, measured: Record
) -> None:
    start = ON_AIR.put(ANALYZING)
    shelf = (measured, TWO)
    done = replace(ANALYZING, shelf=shelf, analyzed=("r3", "r1"), analyzing=None)
    assert track_analyzed(start, answer) == Outcome(
        start.put(done), effects=(SaveShelf(shelf),)
    )


def test_the_tempo_of_its_video_goes_to_the_map_once_and_outlives_the_record() -> None:
    video = "youtube:video000001"
    other = VideoTempo("youtube:other000001", Tempo(90.0, None))
    seen = replace(ONE, youtube_id="video000001")
    start = ON_AIR.put(replace(ANALYZING, shelf=(TWO, seen)))
    start = start.put(AutoplayState(analyzed=(other,)))
    done = track_analyzed(start, TrackAnalyzed(ANALYZE, -9.5, 98.0, 100.0))
    analyzed = (other, VideoTempo(video, Tempo(98.0, 100.0)))
    shelf = (TWO, replace(seen, lufs=-9.5, tempo=analyzed[1].tempo))
    saved = (SaveShelf(shelf), SaveTempos(analyzed))
    assert (done.state[AutoplayState].analyzed, done.effects) == (analyzed, saved)
    left = Delete("r1").apply(done.state).state
    similar = Entry("q1", video, "One", 200.0, similar=True)
    assert unmeasured(left.put(QueueState(items=(similar,)))) == {}


def test_an_answer_for_a_record_that_left_the_shelf_deletes_its_file() -> None:
    start = ON_AIR.put(replace(ANALYZING, shelf=(TWO,)))
    done = LibraryState(shelf=(TWO,), analyzed=("r3", "r1"))
    assert track_analyzed(start, TrackAnalyzed(ANALYZE, -9.5, 98.0, 100.0)) == Outcome(
        start.put(done), effects=(DeleteAudio("r1", in_use=False),)
    )


def test_the_tempo_of_a_record_deleted_during_its_analysis_stays_in_the_map() -> None:
    video = "video000001"
    start = ON_AIR.put(replace(ANALYZING, shelf=(TWO,), analyzing=video))
    analyze = AnalyzeTrack(video, f"memory:shelf:{video}", lane="library.analyze")
    done = track_analyzed(start, TrackAnalyzed(analyze, -9.5, 98.0, 100.0))
    kept = (VideoTempo(f"youtube:{video}", Tempo(98.0, 100.0)),)
    effects = (DeleteAudio(video, in_use=False), SaveTempos(kept))
    assert (done.state[AutoplayState].analyzed, done.effects) == (kept, effects)
