from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.features.autoplay.ops.measure_after_planning import measure_after_planning
from ritmelli.features.autoplay.ops.measured import measured
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.ops.ref_by_id import ref_by_id
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.analysis.effects import AnalyzeTrack
from ritmelli.sources.effects import Resolved


@on(Resolved)
def resolved(state: State, event: Resolved, /) -> Outcome[Result]:
    autoplay, video = state[AutoplayState], event.of.ref
    if autoplay.analyzing != video:
        return ask_tempo(state)
    if state[TransitionState].stage == "planning":
        return measure_after_planning(state, video)
    key = ref_by_id(event) or video
    known = next((each.tempo for each in autoplay.analyzed if each.ref == key), None)
    if known is not None:
        return measured(state, video, known)
    duration = autoplay.analyzing_duration
    analyze = AnalyzeTrack(key, event.stream, duration, lane="autoplay.tempo")
    return Outcome(state, effects=(analyze,))
