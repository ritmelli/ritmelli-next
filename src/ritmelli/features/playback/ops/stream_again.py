from ritmelli.kernel import Outcome, Result, State
from ritmelli.sources.effects import ResolveFailed


def stream_again(state: State, failed: ResolveFailed, /) -> Outcome[Result] | None:
    if failed.again is None:
        return None
    return Outcome(state, reply_on=failed.again)
