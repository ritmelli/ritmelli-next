import pytest

from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.state import LibraryState
from ritmelli.features.queue.state import ChannelWanted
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


@pytest.mark.parametrize(
    ("library", "autoplay"), [("r1", None), (None, "youtube:similar0001")]
)
def test_the_prepare_stops_the_child_of_the_analysis_in_flight(
    library: str | None, autoplay: str | None
) -> None:
    analyzing = LibraryState(shelf=(TWO,), analyzing=library)
    state = State().put(analyzing).put(AutoplayState(analyzing=autoplay))
    state = state.put(QUEUE).put(FINDING)
    assert resolved(state, FOUND) == Outcome(
        state.put(PLANNING),
        effects=(StopAnalysis(), prepared("memory:two", -9.0)),
        events=(ChannelWanted(),),
    )
