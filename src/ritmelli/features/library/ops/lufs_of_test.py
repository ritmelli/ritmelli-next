import pytest

from ritmelli.features.library.ops.lufs_of import lufs_of
from ritmelli.features.library.state import LibraryState, Record, VideoLoudness
from ritmelli.kernel import State

ONE = Record(
    "r1", "One", 200.0, "dQw4w9WgXcQ", None, None, "2000-01-01T00:00:00", lufs=-9.5
)
TWO = Record("r2", "Two", 180.0, "abcdefghijk", None, None, "2000-01-01T00:00:00")
LINK = "youtube:https://soundcloud.com/artist/track"
KEPT = (
    VideoLoudness("youtube:dQw4w9WgXcQ", -20.0),
    VideoLoudness("youtube:abcdefghijk", -12.4),
    VideoLoudness("youtube:zyxwvutsrqp", -7.1),
    VideoLoudness(LINK, -14.3),
)


@pytest.mark.parametrize(
    ("ref", "lufs"),
    [
        ("shelf:r1", -9.5),
        ("shelf:r2", -12.4),
        ("youtube:zyxwvutsrqp", -7.1),
        ("youtube:aaaaaaaaaaa", None),
    ],
)
def test_a_record_gives_its_own_loudness_or_else_the_one_kept_for_its_video(
    ref: str, lufs: float | None
) -> None:
    state = State().put(LibraryState(shelf=(ONE, TWO), loudness=KEPT))
    assert lufs_of(state, ref) == lufs


@pytest.mark.parametrize(
    ("by_id", "lufs"), [("youtube:dQw4w9WgXcQ", -9.5), ("youtube:aaaaaaaaaaa", -14.3)]
)
def test_the_loudness_by_the_id_of_the_site_comes_before_the_one_of_the_link(
    by_id: str, lufs: float
) -> None:
    state = State().put(LibraryState(shelf=(ONE, TWO), loudness=KEPT))
    assert lufs_of(state, LINK, by_id) == lufs
