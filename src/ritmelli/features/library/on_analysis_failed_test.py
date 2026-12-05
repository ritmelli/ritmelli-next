from dataclasses import replace

import pytest

from ritmelli.features.library.on_analysis_failed import analysis_failed
from ritmelli.features.library.on_waited import waited
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import AnalysisFailed, AnalyzeTrack
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.storage.effects import AudioReleased, FindAudio

ONE = Record("r1", "One", 200.0, None, None, None, "2000-01-01T00:00:00")
ANALYZE = AnalyzeTrack("r1", "memory:shelf:r1", lane="library.analyze")
LAP = Waited(Wait(200.0, lane="library.listen"), "2026-01-01T00:00:00+00:00")
LISTENED = LibraryState(
    shelf=(ONE,), listen_ref="shelf:r1", listen_from=30.0, listen_left=200.0
)
PLAYING = State().put(PlaybackState(Track("shelf:r1", "One"), "playing"))


@pytest.mark.parametrize(
    ("reason", "analyzed", "asked"),
    [
        ("RuntimeError: ffmpeg did not exit with code 0: 254", ("r1",), []),
        ("stopped", (), [FindAudio("r1", lane="library.analyze")]),
    ],
)
def test_a_failure_is_not_asked_again_and_a_stopped_child_is_at_the_next_listen(
    reason: str, analyzed: tuple[str, ...], asked: list[FindAudio]
) -> None:
    start = PLAYING.put(replace(LISTENED, analyzing="r1"))
    failed = analysis_failed(start, AnalysisFailed(ANALYZE, reason))
    assert failed == Outcome(PLAYING.put(replace(LISTENED, analyzed=analyzed)))
    lap = waited(failed.state, LAP)
    assert [each for each in lap.effects if isinstance(each, FindAudio)] == asked


@pytest.mark.parametrize(
    ("deck", "released"),
    [("shelf:r2", (AudioReleased("memory:shelf:r1"),)), ("shelf:r1", ())],
)
def test_the_file_of_a_deleted_record_goes_unless_the_deck_plays_it(
    deck: str, released: tuple[AudioReleased, ...]
) -> None:
    start = State().put(PlaybackState(Track(deck, "One"), "playing"))
    analyzing = start.put(LibraryState(analyzing="r1"))
    failed = analysis_failed(analyzing, AnalysisFailed(ANALYZE, "stopped"))
    assert failed == Outcome(start.put(LibraryState()), effects=released)
