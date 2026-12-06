import pytest

from ritmelli.audio.effects import LoadDeck, PrepareTransition
from ritmelli.features.library.state import LibraryState, Record, VideoLoudness
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.on_resolved import resolved
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolve, Resolved

TWO = Record("r2", "Two", 200.0, "abcdefghijk", None, None, "2026-01-01", lufs=-9.0)
KEPT = (VideoLoudness("youtube:abcdefghijk", -11.0),)
FOUND = Resolved(Resolve("youtube:abcdefghijk", lane="transition.next"), "memory:two")
FINDING = TransitionState(stage="finding", qid="q2")
PLANNING = TransitionState(stage="planning", qid="q2")
QUEUE = QueueState(items=(Entry("q2", "youtube:abcdefghijk", "Two"),))
LINK = "youtube:https://soundcloud.com/artist/track"
SAVED = Record(
    "1234567890", "Three", 200.0, "1234567890", None, None, "2026-01-01", lufs=-6.0
)


def prepared(stream: str, lufs: float | None) -> PrepareTransition:
    return PrepareTransition(LoadDeck(stream, 0.0, False, lufs), lane="transition.plan")


@pytest.mark.parametrize(
    ("library", "lufs"),
    [
        (LibraryState(), None),
        (LibraryState(shelf=(TWO,)), -9.0),
        (LibraryState(loudness=KEPT), -11.0),
    ],
)
def test_the_stream_found_prepares_the_next_track_with_its_loudness(
    library: LibraryState, lufs: float | None
) -> None:
    state = State().put(library).put(QUEUE).put(FINDING)
    assert resolved(state, FOUND) == Outcome(
        state.put(PLANNING), effects=(prepared("memory:two", lufs),)
    )


def test_a_next_link_of_another_site_prepares_with_the_loudness_of_its_record() -> None:
    queue = QueueState(items=(Entry("q2", LINK, "Three"),))
    state = State().put(LibraryState(shelf=(SAVED,))).put(queue).put(FINDING)
    found = Resolved(
        Resolve(LINK, lane="transition.next"), "memory:three", "1234567890"
    )
    assert resolved(state, found) == Outcome(
        state.put(PLANNING), effects=(prepared("memory:three", -6.0),)
    )


@pytest.mark.parametrize("queue", [QueueState(), QUEUE])
def test_a_stream_found_after_the_transition_left_finding_does_nothing(
    queue: QueueState,
) -> None:
    state = State().put(queue).put(TransitionState(stage="waiting"))
    assert resolved(state, FOUND) == Outcome(state)
