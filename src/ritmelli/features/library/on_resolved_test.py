import pytest

from ritmelli.features.library.on_resolved import resolved
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import Resolve, Resolved

ONE = Record("r1", "One", 200.0, "video000001", None, None, "2000-01-01")
ANSWER = Resolved(Resolve("youtube:video000001", lane="library.analyze"), "https://s")


@pytest.mark.parametrize(
    ("shelf", "transition"),
    [((ONE,), TransitionState(stage="planning")), ((), TransitionState())],
)
def test_no_analysis_while_planning_or_for_a_record_that_left_the_shelf(
    shelf: tuple[Record, ...], transition: TransitionState
) -> None:
    start = State().put(LibraryState(shelf, analyzing="r1")).put(transition)
    again = Wait(1.0, lane="library.analyze")
    assert resolved(start, ANSWER) == Outcome(start, effects=(again,))
