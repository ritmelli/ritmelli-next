from ritmelli.features.library.state import LibraryState
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.on_audio_found import audio_found
from ritmelli.features.transition.on_resolved_test import (
    FINDING,
    PLANNING,
    TWO,
    prepared,
)
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import AudioFound, FindAudio


def test_the_file_of_a_record_prepares_the_next_track_with_its_loudness() -> None:
    queue = QueueState(items=(Entry("q2", "shelf:r2", "Two"),))
    state = State().put(LibraryState(shelf=(TWO,))).put(queue).put(FINDING)
    found = AudioFound(FindAudio("r2", lane="transition.next"), "memory:shelf:r2")
    assert audio_found(state, found) == Outcome(
        state.put(PLANNING), effects=(prepared("memory:shelf:r2", -9.0),)
    )
