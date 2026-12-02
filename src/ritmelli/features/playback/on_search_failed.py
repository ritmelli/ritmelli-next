from ritmelli.kernel import Outcome, Rejected, Result, State, on
from ritmelli.sources.effects import SearchFailed


@on(SearchFailed)
def search_failed(state: State, event: SearchFailed, /) -> Outcome[Result]:
    refused = Rejected("playback.search_failed", detail=event.reason)
    return Outcome(state, rejected=refused)
