from ritmelli.features.request.request import Request
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.sources.effects import SearchTracks
from ritmelli.testing import run


def test_the_reply_waits_on_a_search_of_the_trimmed_text_with_the_mode_as_tag() -> None:
    searched = SearchTracks("one", 3, 0, tag="queue")
    assert run(State(), Request(" one ", "queue")) == Outcome(
        State(), reply_on=searched
    )


def test_a_text_of_only_spaces_is_refused() -> None:
    refused = Rejected("request.empty")
    assert run(State(), Request("  ")) == Outcome(State(), rejected=refused)


def test_another_searches_eight_hits_over_exact_title_that_searches_five() -> None:
    both = Request("one", another=True, exact_title=True)
    other = SearchTracks("one", 8, 0, tag="now another")
    assert run(State(), both) == Outcome(State(), reply_on=other)
    exact = SearchTracks("one", 5, 0, tag="queue exact")
    only_exact = Request("one", "queue", exact_title=True)
    assert run(State(), only_exact) == Outcome(State(), reply_on=exact)
