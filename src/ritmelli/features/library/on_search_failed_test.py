from ritmelli.features.library.on_search_failed import search_failed
from ritmelli.kernel import Outcome, Rejected, State, message
from ritmelli.sources.effects import SearchFailed, SearchTracks


def test_a_search_that_failed_is_refused_with_the_reason() -> None:
    failed = SearchFailed(SearchTracks("mock:fail", 8, 0), "mock failed")
    refused = Rejected("search.failed", reason="mock failed")
    assert search_failed(State(), failed) == Outcome(State(), rejected=refused)
    assert message(search_failed.__module__, refused.key, **refused.params).text == (
        "The YouTube search failed (mock failed)."
        " Check your internet connection and try again."
    )
