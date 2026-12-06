from ritmelli.features.library.ops.played import played
from ritmelli.features.library.state import LibraryState
from ritmelli.features.library.tuning import RETRY
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.analysis.effects import AnalyzeTrack
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import Resolved


@on(Resolved)
def resolved(state: State, event: Resolved, /) -> Outcome[Result]:
    record = played(state, f"shelf:{state[LibraryState].analyzing}")
    if record is None or state[TransitionState].stage == "planning":
        return Outcome(state, effects=(Wait(RETRY, lane="library.analyze"),))
    analyze = AnalyzeTrack(
        record.id, event.stream, record.duration, lane="library.analyze"
    )
    return Outcome(state, effects=(analyze,))
