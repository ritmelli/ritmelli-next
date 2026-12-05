from ritmelli.features.library.ops.analysis_ended import analysis_ended
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.analysis.effects import AnalysisFailed


@on(AnalysisFailed)
def analysis_failed(state: State, event: AnalysisFailed, /) -> Outcome[Result]:
    if event.reason == "stopped":
        return Outcome(analysis_ended(state))
    return Outcome(analysis_ended(state, event.of.record))
