from ritmelli.features.transition.ops.given_up import given_up
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import ResolveFailed


@on(ResolveFailed)
def resolve_failed(state: State, _event: ResolveFailed, /) -> Outcome[Result]:
    return given_up(state, "finding")
