from typing import cast

from ritmelli.features.library.search import Search
from ritmelli.kernel import Outcome, Rejected, Role, State
from ritmelli.sources.effects import SearchTracks
from ritmelli.testing import run


def test_the_reply_waits_on_the_trimmed_text_with_count_and_start_in_bounds() -> None:
    high = run(State(), Search(" one ", 50, 999))
    low = run(State(), Search("one", 0, -5))
    assert high == Outcome(State(), reply_on=SearchTracks("one", 20, 180))
    assert low.reply_on == SearchTracks("one", 1, 0)
    assert run(State(), Search("one")).reply_on == SearchTracks("one", 8, 0)
    effect = cast(SearchTracks, high.reply_on)
    assert (type(effect.count), type(effect.start)) == (int, int)


def test_a_text_of_only_spaces_is_refused() -> None:
    assert run(State(), Search("  ")) == Outcome(
        State(), rejected=Rejected("search.empty")
    )


def test_the_pc_and_the_phone_search_and_wait_up_to_30_s() -> None:
    assert Search.ROLES == {Role.PC, Role.PHONE}
    assert Search.TIMEOUT == 30.0
