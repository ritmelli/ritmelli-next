from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.features.autoplay.ops.unmeasured import unmeasured
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.analysis.effects import AnalyzeTrack
from ritmelli.sources.effects import Resolved


@on(Resolved)
def resolved(state: State, event: Resolved, /) -> Outcome[Result]:
    video = event.of.ref
    duration = unmeasured(state).get(video)
    if duration is None or state[TransitionState].stage == "planning":
        return ask_tempo(state)
    analyze = AnalyzeTrack(video, event.stream, duration, lane="autoplay.tempo")
    return Outcome(state, effects=(analyze,))
