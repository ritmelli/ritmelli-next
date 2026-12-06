import pytest

from ritmelli.features.library.ops.ref_by_id import ref_by_id
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.kernel import State
from ritmelli.sources.effects import Resolve, Resolved
from ritmelli.storage.effects import AudioFound, FindAudio

LINK = "youtube:https://soundcloud.com/artist/track"
SHELF = (
    Record("r1", "One", 200.0, "dQw4w9WgXcQ", None, None, "2000-01-01"),
    Record("r2", "Two", 180.0, None, None, None, "2000-01-01"),
)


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
        (AudioFound(FindAudio("r1"), "library/one.webm"), "youtube:dQw4w9WgXcQ"),
        (AudioFound(FindAudio("r2"), "library/two.webm"), None),
        (AudioFound(FindAudio("r3"), "library/three.webm"), None),
    ],
)
def test_a_stream_or_the_file_of_a_record_is_named_by_the_id_its_site_gives_it(
    found: Resolved | AudioFound, ref: str | None
) -> None:
    state = State().put(LibraryState(shelf=SHELF))
    assert ref_by_id(state, found) == ref
