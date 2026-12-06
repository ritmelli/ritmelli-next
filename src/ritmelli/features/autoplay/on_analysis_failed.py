from ritmelli.features.autoplay.ops.measure_after_planning import measure_after_planning
from ritmelli.features.autoplay.ops.measured import measured
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.analysis.effects import AnalysisFailed


@on(AnalysisFailed)
def analysis_failed(state: State, event: AnalysisFailed, /) -> Outcome[Result]:
    if state[TransitionState].stage == "planning":
        return measure_after_planning(state, event.of.record)
    return measured(state, event.of.record, None)
