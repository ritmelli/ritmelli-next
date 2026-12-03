from ritmelli.features.autoplay.ops.ask_similar import ask_similar
from ritmelli.features.autoplay.state import SimilarAsked
from ritmelli.kernel import Outcome, Result, State, on


@on(SimilarAsked)
def similar_asked(state: State, _event: SimilarAsked, /) -> Outcome[Result]:
    return Outcome(state, effects=ask_similar(state))
