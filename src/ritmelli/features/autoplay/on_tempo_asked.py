from ritmelli.features.autoplay.ops.look_again import look_again
from ritmelli.features.autoplay.state import TempoAsked
from ritmelli.kernel import Outcome, Result, State, on


@on(TempoAsked)
def tempo_asked(state: State, _event: TempoAsked, /) -> Outcome[Result]:
    return look_again(state)
