from ritmelli.kernel import Emit, runs
from ritmelli.ports.analysis.effects import (
    AnalysisFailed,
    AnalyzeTrack,
    StopAnalysis,
    TrackAnalyzed,
)


@runs(AnalyzeTrack, rail="general")
def analyze_track(effect: AnalyzeTrack, emit: Emit, /) -> None:
    if effect.stream.endswith(":broken"):
        emit(AnalysisFailed(effect, "mock stream broken"))
    else:
        emit(TrackAnalyzed(effect, -14.0, 120.0, 120.0))


@runs(StopAnalysis, rail="general")
def stop_analysis(_effect: StopAnalysis, _emit: Emit, /) -> None:
    pass
