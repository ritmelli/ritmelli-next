from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.queue.ops.video_of import video_of
from ritmelli.kernel import State

ADDED = "2026-01-01T00:00:00+00:00"
NO_VIDEO = Record("r1", "One", None, None, None, None, ADDED)
VIDEO = Record("r2", "Two", None, "abcdefghijk", None, None, ADDED)


def test_a_record_with_a_video_is_that_video_and_one_without_is_itself() -> None:
    shelf = State().put(LibraryState(shelf=(NO_VIDEO, VIDEO)))
    assert video_of(shelf, "shelf:r2") == "youtube:abcdefghijk"
    assert video_of(shelf, "shelf:r1") == "shelf:r1"


def test_a_link_is_the_video_its_stream_gave_and_a_named_ref_keeps_its_own() -> None:
    live = "youtube:https://www.youtube.com/live/abcdefghijk?si=deck"
    assert video_of(State(), live, "abcdefghijk") == "youtube:abcdefghijk"
    assert video_of(State(), live) == live
    for named in ("youtube:bcdefghijkl", "mock:one"):
        assert video_of(State(), named, "abcdefghijk") == named
