import pytest

from ritmelli.features.playback.ops.filled import filled
from ritmelli.features.playback.state import Track
from ritmelli.sources.effects import Resolve, Resolved

SOUNDCLOUD = "https://soundcloud.com/artist/track"
THUMB = "https://i.ytimg.com/vi/abcdefghijk/mqdefault.jpg"
PASTED = [
    (Track("youtube:abcdefghijk", "https://youtu.be/abcdefghijk"), "Moons", "Moons"),
    (Track(f"youtube:{SOUNDCLOUD}", SOUNDCLOUD), None, SOUNDCLOUD),
]


def stream(track: Track, title: str | None) -> Resolved:
    return Resolved(Resolve(track.ref), "e.com/1", None, 213.0, title, "Vale", THUMB)


@pytest.mark.parametrize(("track", "title", "shown"), PASTED)
def test_a_pasted_link_takes_the_title_channel_length_and_cover_of_its_stream(
    track: Track, title: str | None, shown: str
) -> None:
    told = Track(track.ref, shown, 213.0, "Vale", THUMB)
    assert filled(track, stream(track, title)) == told


def test_a_track_keeps_the_title_channel_length_and_cover_it_has() -> None:
    track = Track("youtube:abcdefghijk", "Two", 200.0, "Kept", "https://e.com/2.jpg")
    assert filled(track, stream(track, "Moons")) == track
