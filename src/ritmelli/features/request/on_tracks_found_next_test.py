from ritmelli.features.autoplay.state import EntryAdded
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.request.on_tracks_found import Requested
from ritmelli.features.request.on_tracks_found_test import NEW, ZERO, found
from ritmelli.features.transition.state import NextChanged
from ritmelli.kernel import Outcome, State


def test_a_request_queued_before_the_similar_entries_is_the_new_first() -> None:
    similar = Entry("q2", "mock:two", "Two", similar=True)
    queue = QueueState(items=(similar,), next_qid=5)
    start = State().put(queue).put(PlaybackState(ZERO, "playing"))
    entry = Entry("q5", NEW.ref, "New", 90.0, "Channel", "mock:thumb")
    queued = QueueState(items=(entry, similar), next_qid=6)
    assert found(start, (NEW,), "queue") == Outcome(
        start.put(queued),
        events=(NextChanged(), EntryAdded()),
        result=Requested("queued", "New", 1),
    )
