from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_similar import ask_similar
from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked
from ritmelli.features.autoplay.tuning import MEASURE_AFTER
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait


@on(SimilarAsked)
def similar_asked(state: State, event: SimilarAsked, /) -> Outcome[Result]:
    asked = ask_similar(state)
    if not event.new_track:
        return Outcome(state, effects=asked)
    left = state.put(replace(state[AutoplayState], settled=False))
    wait = Wait(MEASURE_AFTER, lane="autoplay.settle")
    return Outcome(left, effects=(*asked, wait))
