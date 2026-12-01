from ritmelli.features.playback.on_search_failed import search_failed
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.sources.effects import SearchFailed, SearchTracks


def test_a_failed_search_refuses_with_its_reason() -> None:
    failed = SearchFailed(SearchTracks("two", 1, 0), "offline")
    assert search_failed(State(), failed) == Outcome(
        State(), rejected=Rejected("playback.search_failed", detail="offline")
    )
