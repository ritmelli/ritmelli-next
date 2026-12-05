from ritmelli.features.library.ops.analysis_ended import analysis_ended
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.analysis.effects import AnalyzeTrack
from ritmelli.storage.effects import AudioFound


@on(AudioFound)
def audio_found(state: State, event: AudioFound, /) -> Outcome[Result]:
    if state[TransitionState].stage == "planning":
        return analysis_ended(state, event.of.record, event.stream, next_listen=True)
    analyze = AnalyzeTrack(event.of.record, event.stream, lane="library.analyze")
    return Outcome(state, effects=(analyze,))
