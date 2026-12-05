from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.delete import Delete
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.testing import run

ADDED = "2000-01-01T00:00:00"


def test_a_deleted_record_before_the_similar_entries_orders_them_again() -> None:
    slow = Record(
        "r1", "Slow", 200.0, None, None, None, ADDED, tempo=Tempo(118.0, 120.0)
    )
    late = Record(
        "r2", "Late", 200.0, None, None, None, ADDED, tempo=Tempo(139.0, 139.0)
    )
    near = Entry("q3", "youtube:near0000001", "Near", 200.0, similar=True)
    fast = Entry("q4", "youtube:fast0000001", "Fast", 200.0, similar=True)
    tempos = (
        VideoTempo(near.ref, Tempo(121.0, 121.0)),
        VideoTempo(fast.ref, Tempo(140.0, 140.0)),
    )
    items = (
        Entry("q1", "shelf:r1", "Slow"),
        Entry("q2", "shelf:r2", "Late"),
        fast,
        near,
    )
    start = State().put(LibraryState(shelf=(slow, late))).put(QueueState(items=items))
    start = start.put(PlaybackState(Track("mock:zero", "Zero"), "playing"))
    left = run(start.put(AutoplayState(analyzed=tempos)), Delete("r2")).state
    assert [each.qid for each in left[QueueState].items] == ["q1", "q3", "q4"]
