import pytest

from ritmelli.features.playback.state import Track
from ritmelli.features.queue.ops.wants_channel import wants_channel
from ritmelli.features.queue.state import Entry

VIDEO = "youtube:abcdefghijk"
LIVE = "https://www.youtube.com/live/abcdefghijk?si=x"


@pytest.mark.parametrize(
    ("track", "asked"),
    [
        (Track(VIDEO, "One"), VIDEO),
        (Track(f"youtube:{LIVE}", "Live", video="abcdefghijk"), VIDEO),
        (Entry("q1", f"youtube:{LIVE}", "Live"), None),
        (Track(f"youtube:{LIVE}", LIVE, video=LIVE), None),
        (Track("shelf:r1", "One", video="abcdefghijk"), None),
        (Track(VIDEO, "One", channel="Kept"), None),
    ],
)
def test_the_channel_is_asked_by_the_video_of_the_ref_else_by_the_one_kept(
    track: Track | Entry, asked: str | None
) -> None:
    assert wants_channel(track) == asked
