from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.features.autoplay.ops.measure_after_planning import measure_after_planning
from ritmelli.features.autoplay.ops.unmeasured import unmeasured
from ritmelli.features.queue.state import QueueState
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.analysis.effects import AnalyzeTrack
from ritmelli.sources.effects import Resolved


@on(Resolved)
def resolved(state: State, event: Resolved, /) -> Outcome[Result]:
    video = event.of.ref
    left = {each.ref: each.duration for each in state[QueueState].history}
    duration = unmeasured(state).get(video) or left.get(video)
    if duration is None:
        return ask_tempo(state)
    if state[TransitionState].stage == "planning":
        return measure_after_planning(state, video)
    analyze = AnalyzeTrack(video, event.stream, duration, lane="autoplay.tempo")
    return Outcome(state, effects=(analyze,))
