from ritmelli.features.playback.state import SwapAsked
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.storage.effects import FindAudio


@on(SwapAsked)
def swap_asked(state: State, event: SwapAsked, /) -> Outcome[Result]:
    return Outcome(state, effects=(FindAudio(event.record, lane="playback.swap"),))
