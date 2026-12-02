from ritmelli.features.playback.state import Track
from ritmelli.features.queue.ops.forget import forget
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State

GONE = Entry("q1", "shelf:r1", "One")
KEPT = Entry("q2", "shelf:r2", "Two")
AGAIN = Entry("q3", "shelf:r1", "One")


def test_the_entries_and_tracks_of_the_ref_leave_the_queue_order_and_history() -> None:
    queue = QueueState(
        items=(GONE, KEPT, AGAIN),
        shuffle=True,
        built_order=("q3", "q2", "q1"),
        history=(Track("shelf:r1", "One"), Track("shelf:r2", "Two")),
    )
    left = QueueState(
        items=(KEPT,),
        shuffle=True,
        built_order=("q2",),
        history=(Track("shelf:r2", "Two"),),
    )
    assert forget(State().put(queue), "shelf:r1") == State().put(left)
