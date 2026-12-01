from ritmelli.features.request.on_tracks_found import Requested
from ritmelli.kernel import Outcome, Rejected, State, on
from ritmelli.sources.effects import SearchFailed


@on(SearchFailed)
def search_failed(state: State, event: SearchFailed, /) -> Outcome[Requested]:
    refused = Rejected("request.search_failed", detail=event.reason)
    return Outcome(state, rejected=refused)
