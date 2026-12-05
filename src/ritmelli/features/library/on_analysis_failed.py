from dataclasses import replace

from ritmelli.features.library.ops.analysis_ended import analysis_ended
from ritmelli.features.library.ops.played import played
from ritmelli.features.library.tuning import FAILED_AGAIN_AFTER, RETRY
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.analysis.effects import AnalysisFailed
from ritmelli.ports.clock.effects import Wait
from ritmelli.ports.ffmpeg.tuning import EXIT_S


@on(AnalysisFailed)
def analysis_failed(state: State, event: AnalysisFailed, /) -> Outcome[Result]:
    if played(state, f"shelf:{event.of.record}") is None:
        return Outcome(state, effects=(Wait(EXIT_S, lane="library.analyze"),))
    if event.reason == "stopped":
        return Outcome(state, effects=(Wait(RETRY, lane="library.analyze"),))
    ended = analysis_ended(state, event.of.record)
    again = Wait(FAILED_AGAIN_AFTER, lane=f"library.failed:{event.of.record}")
    return replace(ended, effects=(*ended.effects, again))
