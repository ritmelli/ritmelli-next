from dataclasses import replace

import pytest

from ritmelli.features.library.on_analysis_failed import analysis_failed
from ritmelli.features.library.on_waited import waited
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import AnalysisFailed, AnalyzeTrack
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.storage.effects import DeleteAudio, FindAudio

ONE = Record("r1", "One", 200.0, None, None, None, "2000-01-01T00:00:00")
ANALYZE = AnalyzeTrack("r1", "memory:shelf:r1", lane="library.analyze")
LAP = Waited(Wait(200.0, lane="library.listen"), "2026-01-01T00:00:00+00:00")
EXITED = Waited(Wait(1.0, lane="library.analyze"), "2026-01-01T00:00:00+00:00")
LOOKED = Waited(Wait(1.0, lane="library.analyze"), "2026-01-01T00:00:00+00:00")
LISTENED = LibraryState(
    shelf=(ONE,), listen_ref="shelf:r1", listen_from=30.0, listen_left=200.0
)
PLAYING = State().put(PlaybackState(Track("shelf:r1", "One"), "playing"))


@pytest.mark.parametrize(
    ("reason", "after", "looks", "asked"),
    [
        (
            "RuntimeError: ffmpeg did not exit with code 0: 254",
            replace(LISTENED, analyzed=("r1",)),
            (),
            (),
        ),
        (
            "stopped",
            replace(LISTENED, analyzing="r1"),
            (LOOKED.of,),
            (FindAudio("r1", lane="library.analyze"),),
        ),
    ],
)
def test_a_failure_is_not_asked_again_and_a_stopped_child_looks_again(
    reason: str,
    after: LibraryState,
    looks: tuple[Wait, ...],
    asked: tuple[FindAudio, ...],
) -> None:
    start = PLAYING.put(replace(LISTENED, analyzing="r1"))
    failed = analysis_failed(start, AnalysisFailed(ANALYZE, reason))
    assert failed == Outcome(PLAYING.put(after), effects=looks)
    assert waited(failed.state, LOOKED) == Outcome(failed.state, effects=asked)
    lap = waited(failed.state, LAP)
    assert [each for each in lap.effects if isinstance(each, FindAudio)] == []


@pytest.mark.parametrize(
    ("deck", "in_use"),
    [("shelf:r2", False), ("shelf:r1", True)],
)
def test_the_file_of_a_deleted_record_goes_after_ffmpeg_or_when_the_deck_lets_go(
    deck: str, in_use: bool
) -> None:
    start = State().put(PlaybackState(Track(deck, "One"), "playing"))
    analyzing = start.put(LibraryState(analyzing="r1"))
    failed = analysis_failed(analyzing, AnalysisFailed(ANALYZE, "stopped"))
    assert failed == Outcome(analyzing, effects=(EXITED.of,))
    ended = waited(failed.state, EXITED)
    deleted = (DeleteAudio("r1", in_use=in_use),)
    assert ended == Outcome(start.put(LibraryState(analyzed=("r1",))), effects=deleted)
