from ritmelli.features.transition.ops.prepare import prepare
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import Resolved


@on(Resolved)
def resolved(state: State, event: Resolved, /) -> Outcome[Result]:
    return prepare(state, event.of.ref, event.stream)
