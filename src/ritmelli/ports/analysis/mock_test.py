from ritmelli.kernel import Event
from ritmelli.ports.analysis.effects import (
    AnalysisFailed,
    AnalyzeTrack,
    StopAnalysis,
    TrackAnalyzed,
)
from ritmelli.ports.analysis.mock import analyze_track, stop_analysis


def test_the_mock_measures_each_record_alike_and_a_broken_stream_fails() -> None:
    asked, broken = AnalyzeTrack("r1", "one.flac"), AnalyzeTrack("r2", "two:broken")
    events: list[Event] = []
    analyze_track(asked, events.append)
    stop_analysis(StopAnalysis(), events.append)
    analyze_track(broken, events.append)
    assert events == [
        TrackAnalyzed(asked, -14.0, 120.0, 120.0),
        AnalysisFailed(broken, "mock stream broken"),
    ]
