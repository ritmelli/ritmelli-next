from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.queue.ops.track_video import track_video
from ritmelli.kernel import State

ADDED = "2026-01-01T00:00:00+00:00"
ID = "abcdefghijk"
LOCAL = Record("r1", "One", None, None, None, None, ADDED)
SAVED = Record("r2", "Two", None, ID, None, None, ADDED)
LINK = "https://example.com/two"


def test_a_video_is_its_id_or_link_and_a_record_gives_its_own_if_it_has_one() -> None:
    shelf = State().put(LibraryState(shelf=(LOCAL, SAVED)))
    refs = (f"youtube:{ID}", f"youtube:{LINK}", "shelf:r2", "shelf:r1", "mock:one")
    videos = [ID, LINK, ID, None, None]
    assert [track_video(shelf, each) for each in refs] == videos
