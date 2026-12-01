from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.queue.ops.shelved import shelved
from ritmelli.kernel import State

R1 = Record("r1", "One", None, None, None, None, "2026-01-01T00:00:00+00:00")
R2 = Record("r2", "Two", None, "abcdefghijk", None, None, "2026-01-01T00:00:00+00:00")
SHELF = State().put(LibraryState(shelf=(R1, R2)))


def test_the_record_with_the_video_is_found_past_one_without_a_video() -> None:
    assert shelved(SHELF, "abcdefghijk") == R2
