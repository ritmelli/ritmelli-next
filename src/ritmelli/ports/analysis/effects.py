from dataclasses import dataclass

from ritmelli.kernel import Effect, Event


@dataclass(frozen=True)
class AnalyzeTrack(Effect):
    record: str
    stream: str
    duration: float | None = None


@dataclass(frozen=True)
class TrackAnalyzed(Event):
    of: AnalyzeTrack
    lufs: float | None
    start_bpm: float | None
    end_bpm: float | None


@dataclass(frozen=True)
class AnalysisFailed(Event):
    of: AnalyzeTrack
    reason: str


@dataclass(frozen=True)
class StopAnalysis(Effect):
    pass
