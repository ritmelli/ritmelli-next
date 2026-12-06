from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.enqueue import Enqueue
from ritmelli.features.queue.move import Move
from ritmelli.features.queue.remove import Remove
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.testing import run

ADDED = "2026-01-01T00:00:00+00:00"
LATE = Record("r3", "Late", 200.0, None, None, None, ADDED, tempo=Tempo(139.0, 139.0))
SLOW = Record("r4", "Slow", 200.0, None, None, None, ADDED, tempo=Tempo(118.0, 120.0))
NEAR = Entry("q1", "youtube:near0000001", "Near", 200.0, similar=True)
FAST = Entry("q2", "youtube:fast0000001", "Fast", 200.0, similar=True)
MEASURED = AutoplayState(
    analyzed=(
        VideoTempo(NEAR.ref, Tempo(121.0, 121.0)),
        VideoTempo(FAST.ref, Tempo(140.0, 140.0)),
    )
)
PLAYING = (
    State()
    .put(PlaybackState(Track("mock:zero", "Zero"), "playing"))
    .put(LibraryState(shelf=(LATE, SLOW)))
    .put(MEASURED)
)


def mine(qid: str, record: Record, /) -> Entry:
    return Entry(qid, f"shelf:{record.id}", record.title, record.duration)


def queued(*items: Entry) -> State:
    return PLAYING.put(QueueState(items=items, next_qid=5))


def order(state: State, /) -> list[str]:
    return [each.qid for each in state[QueueState].items]


def test_an_entry_put_before_the_similar_entries_orders_them_from_its_end() -> None:
    assert order(run(queued(NEAR, FAST), Enqueue(id="r3")).state) == ["q5", "q2", "q1"]


def test_moving_the_entry_before_the_similar_entries_orders_them_again() -> None:
    start = queued(mine("q3", LATE), mine("q4", SLOW), NEAR, FAST)
    assert order(run(start, Move("q3", 1)).state) == ["q4", "q3", "q2", "q1"]


def test_removing_the_entry_before_the_similar_entries_orders_them_again() -> None:
    start = queued(mine("q4", SLOW), mine("q3", LATE), FAST, NEAR)
    assert order(run(start, Remove("q3")).state) == ["q4", "q1", "q2"]
