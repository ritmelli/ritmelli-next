from dataclasses import replace

import pytest

from ritmelli.features.library.on_resolve_failed import resolve_failed
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import Resolve, ResolveFailed

ONE = Record("r1", "One", 200.0, "video000001", None, None, "2026-01-01")
FAILED = ResolveFailed(Resolve("youtube:video000001", lane="library.analyze"), "gone")


@pytest.mark.parametrize(
    ("shelf", "after", "wait"),
    [
        (
            (ONE,),
            LibraryState((ONE,), analyzed=("r1",)),
            Wait(600.0, lane="library.failed:r1"),
        ),
        ((), LibraryState(analyzing="r1"), Wait(1.0, lane="library.analyze")),
    ],
)
def test_a_video_that_did_not_resolve_waits_ten_minutes_unless_its_record_left(
    shelf: tuple[Record, ...], after: LibraryState, wait: Wait
) -> None:
    start = State().put(LibraryState(shelf, analyzing="r1"))
    assert resolve_failed(start, FAILED) == Outcome(State().put(after), effects=(wait,))


def test_a_failed_try_with_another_left_asks_it_and_the_analysis_waits() -> None:
    start = State().put(LibraryState((ONE,), analyzing="r1"))
    again = replace(FAILED.of, attempt=2, until=15.0)
    tried = replace(FAILED, again=again)
    assert resolve_failed(start, tried) == Outcome(start, reply_on=again)
