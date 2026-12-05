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
from ritmelli.storage.effects import DeleteAudio, FindAudio, SaveShelf, SaveTempos

ONE = Record("r1", "One", 200.0, None, None, None, "2000-01-01T00:00:00", lufs=-14.2)
TWO = Record("r2", "Two", 180.0, None, None, None, "2000-01-01T00:00:00")
ANALYZE = AnalyzeTrack("r1", "memory:shelf:r1", lane="library.analyze")
ANALYZING = LibraryState(shelf=(ONE, TWO), analyzed=("r3",), analyzing="r1")
ON_AIR = State().put(PlaybackState(Track("shelf:r2", "Two"), "playing"))
ROW = VideoTempo("youtube:video000001", Tempo(98.0, 100.0))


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


def test_the_record_on_the_deck_whose_listen_came_meanwhile_is_asked_next() -> None:
    listened = replace(ANALYZING, listen_ref="shelf:r2", listen_left=180.0)
    start = ON_AIR.put(listened)
    measured = replace(ONE, lufs=-9.5, tempo=Tempo(98.0, 100.0))
    asked = replace(
        listened, shelf=(measured, TWO), analyzed=("r3", "r1"), analyzing="r2"
    )
    find = FindAudio("r2", lane="library.analyze")
    assert track_analyzed(start, TrackAnalyzed(ANALYZE, -9.5, 98.0, 100.0)) == Outcome(
        start.put(asked), effects=(SaveShelf((measured, TWO)), find)
    )


@pytest.mark.parametrize(
    ("record", "kept", "saved"),
    [("r1", (), ()), ("video000001", (ROW,), (SaveTempos((ROW,)),))],
)
def test_an_answer_for_a_record_that_left_the_shelf_deletes_its_file(
    record: str, kept: tuple[VideoTempo, ...], saved: tuple[SaveTempos, ...]
) -> None:
    left = replace(ANALYZING, shelf=(TWO,), listen_ref="shelf:r2", listen_left=180.0)
    start = ON_AIR.put(replace(left, analyzing=record)).put(AutoplayState())
    analyze = AnalyzeTrack(record, f"memory:shelf:{record}", lane="library.analyze")
    done = replace(left, analyzed=("r3", record), analyzing="r2")
    find = FindAudio("r2", lane="library.analyze")
    gone = (DeleteAudio(record, in_use=False), find, *saved)
    assert track_analyzed(start, TrackAnalyzed(analyze, -9.5, 98.0, 100.0)) == Outcome(
        start.put(done).put(AutoplayState(analyzed=kept)), effects=gone
    )


def test_the_tempo_of_its_video_goes_to_the_map_once_and_outlives_the_record() -> None:
    other = VideoTempo("youtube:other000001", Tempo(90.0, None))
    seen = replace(ONE, youtube_id="video000001")
    listened = replace(ANALYZING, listen_ref="shelf:r2", listen_left=180.0)
    start = ON_AIR.put(replace(listened, shelf=(TWO, seen)))
    start = start.put(AutoplayState(analyzed=(other,)))
    done = track_analyzed(start, TrackAnalyzed(ANALYZE, -9.5, 98.0, 100.0))
    analyzed = (other, ROW)
    shelf = (TWO, replace(seen, lufs=-9.5, tempo=ROW.tempo))
    find = FindAudio("r2", lane="library.analyze")
    saved = (SaveShelf(shelf), find, SaveTempos(analyzed))
    assert (done.state[AutoplayState].analyzed, done.effects) == (analyzed, saved)
    left = Delete("r1").apply(done.state).state
    similar = Entry("q1", ROW.ref, "One", 200.0, similar=True)
    assert unmeasured(left.put(QueueState(items=(similar,)))) == {}
