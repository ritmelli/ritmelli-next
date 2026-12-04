import pytest

from ritmelli.features.library.ops.heard_as import heard_as
from ritmelli.features.library.state import LibraryState
from ritmelli.kernel import State


@pytest.mark.parametrize(
    ("listened", "after"), [("mock:two", "shelf:two"), ("mock:one", "mock:one")]
)
def test_the_listen_of_the_stream_goes_on_as_the_record(
    listened: str, after: str
) -> None:
    start = State().put(LibraryState(listen_ref=listened, listen_left=12.0))
    heard = LibraryState(listen_ref=after, listen_left=12.0)
    assert heard_as(start, "mock:two", "shelf:two") == State().put(heard)
