import pytest

from ritmelli.features.library.ops.ref_by_id import ref_by_id
from ritmelli.sources.effects import Resolve, Resolved
from ritmelli.storage.effects import AudioFound, FindAudio

LINK = "youtube:https://soundcloud.com/artist/track"


@pytest.mark.parametrize(
    ("found", "ref"),
    [
        (
            Resolved(Resolve(LINK), "https://e.com/3", "1234567890"),
            "youtube:1234567890",
        ),
        (
            Resolved(Resolve("youtube:dQw4w9WgXcQ"), "https://e.com/1", "dQw4w9WgXcQ"),
            "youtube:dQw4w9WgXcQ",
        ),
        (Resolved(Resolve("mock:one"), "memory:mock:one"), None),
        (AudioFound(FindAudio("r1"), "library/one.webm"), None),
    ],
)
def test_a_stream_is_named_by_the_id_its_site_gives_it(
    found: Resolved | AudioFound, ref: str | None
) -> None:
    assert ref_by_id(found) == ref
