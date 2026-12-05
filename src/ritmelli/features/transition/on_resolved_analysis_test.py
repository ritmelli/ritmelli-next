from ritmelli.features.library.state import LibraryState
from ritmelli.features.transition.on_resolved import resolved
from ritmelli.features.transition.on_resolved_test import (
    FINDING,
    FOUND,
    PLANNING,
    QUEUE,
    TWO,
    prepared,
)
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import StopAnalysis


def test_the_prepare_stops_the_child_of_the_analysis_in_flight() -> None:
    library = LibraryState(shelf=(TWO,), analyzing="r1")
    state = State().put(library).put(QUEUE).put(FINDING)
    assert resolved(state, FOUND) == Outcome(
        state.put(PLANNING),
        effects=(StopAnalysis(), prepared("memory:two", -9.0)),
    )
