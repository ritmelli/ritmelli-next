import pytest

from ritmelli.audio.effects import LoadDeck, PrepareTransition
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.on_resolved import resolved
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolve, Resolved

TWO = Record("r2", "Two", 200.0, "abcdefghijk", None, None, "2026-01-01", lufs=-9.0)
FOUND = Resolved(Resolve("youtube:abcdefghijk", lane="transition.next"), "memory:two")
FINDING = TransitionState(stage="finding", qid="q2")
PLANNING = TransitionState(stage="planning", qid="q2")
QUEUE = QueueState(items=(Entry("q2", "youtube:abcdefghijk", "Two"),))


def prepared(stream: str, lufs: float | None) -> PrepareTransition:
    return PrepareTransition(LoadDeck(stream, 0.0, False, lufs), lane="transition.plan")


@pytest.mark.parametrize(("shelf", "lufs"), [((), None), ((TWO,), -9.0)])
def test_the_stream_found_prepares_the_next_track_with_the_loudness_of_its_record(
    shelf: tuple[Record, ...], lufs: float | None
) -> None:
    state = State().put(LibraryState(shelf=shelf)).put(QUEUE).put(FINDING)
    assert resolved(state, FOUND) == Outcome(
        state.put(PLANNING), effects=(prepared("memory:two", lufs),)
    )


@pytest.mark.parametrize("queue", [QueueState(), QUEUE])
def test_a_stream_found_after_the_transition_left_finding_does_nothing(
    queue: QueueState,
) -> None:
    state = State().put(queue).put(TransitionState(stage="waiting"))
    assert resolved(state, FOUND) == Outcome(state)
