from ritmelli.features.library.ops.analysis_if_due import analysis_if_due
from ritmelli.features.library.state import AnalysisAsked
from ritmelli.kernel import Outcome, Result, State, on


@on(AnalysisAsked)
def analysis_asked(state: State, event: AnalysisAsked, /) -> Outcome[Result]:
    return analysis_if_due(state, event.record, ())
