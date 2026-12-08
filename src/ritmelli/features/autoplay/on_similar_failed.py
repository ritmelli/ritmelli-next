from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_similar import ask_similar
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.autoplay.tuning import SIMILAR_AGAIN_AFTER
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import SimilarFailed


@on(SimilarFailed)
def similar_failed(state: State, _event: SimilarFailed, /) -> Outcome[Result]:
    answered = state.put(replace(state[AutoplayState], asking_similar=False))
    again = Wait(SIMILAR_AGAIN_AFTER, lane="autoplay.similar")
    return Outcome(answered, effects=(again,) if ask_similar(answered).effects else ())
