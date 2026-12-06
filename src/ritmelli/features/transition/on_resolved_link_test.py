import pytest

from ritmelli.audio.effects import LoadDeck, PrepareTransition
from ritmelli.features.library.state import LibraryState, Record, VideoLoudness
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.on_resolved import resolved
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolve, Resolved

LINK = "youtube:https://soundcloud.com/artist/track"
SAVED = Record(
    "1234567890", "Three", 200.0, "1234567890", None, None, "2026-01-01", lufs=-6.0
)
HEARD = (VideoLoudness(LINK, -14.3),)
QUEUE = QueueState(items=(Entry("q2", LINK, "Three"),))
FOUND = Resolved(Resolve(LINK, lane="transition.next"), "memory:three", "1234567890")
FINDING = TransitionState(stage="finding", qid="q2")
PLANNING = TransitionState(stage="planning", qid="q2")


@pytest.mark.parametrize(
    ("library", "lufs"),
    [
        (LibraryState(shelf=(SAVED,), loudness=HEARD), -6.0),
        (LibraryState(loudness=HEARD), -14.3),
    ],
)
def test_a_next_link_of_another_site_prepares_with_the_loudness_of_its_record_or_link(
    library: LibraryState, lufs: float
) -> None:
    state = State().put(library).put(QUEUE).put(FINDING)
    load = LoadDeck("memory:three", 0.0, False, lufs)
    assert resolved(state, FOUND) == Outcome(
        state.put(PLANNING), effects=(PrepareTransition(load, lane="transition.plan"),)
    )
