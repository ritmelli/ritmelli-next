import pytest

from ritmelli.features.playback.state import Track
from ritmelli.features.queue.ops.wants_channel import wants_channel
from ritmelli.features.queue.state import Entry

LIVE = "https://www.youtube.com/live/abcdefghijk?si=x"


@pytest.mark.parametrize(
    "track",
    [
        Entry("q1", f"youtube:{LIVE}", "Live"),
        Track(f"youtube:{LIVE}", LIVE, video=LIVE),
        Track("shelf:r1", "One", video="abcdefghijk"),
    ],
)
def test_no_channel_is_asked_without_a_youtube_ref_and_video_id(
    track: Track | Entry,
) -> None:
    assert wants_channel(track) is None
