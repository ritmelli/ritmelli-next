from ritmelli.features.library.on_tracks_found import Found
from ritmelli.kernel import Outcome, Rejected, State, on
from ritmelli.sources.effects import SearchFailed


@on(SearchFailed)
def search_failed(state: State, event: SearchFailed, /) -> Outcome[Found]:
    return Outcome(state, rejected=Rejected("search.failed", reason=event.reason))
