from dataclasses import replace

from ritmelli.audio.effects import PositionRead, ReadPosition
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.window.on_position_read import position_read
from ritmelli.kernel import Outcome, State
from ritmelli.ports.window.effects import CloseWindow
from ritmelli.storage.effects import SaveShelf


def test_the_record_keeps_its_second_and_then_the_window_closes() -> None:
    record = Record("r1", "One", 200.0, None, None, None, "2000-01-01T00:00:00")
    shelf = (replace(record, last_position=42.0),)
    read = PositionRead(ReadPosition("shelf:r1"), 42.0)
    after = State().put(LibraryState(shelf=shelf))
    assert position_read(State().put(LibraryState(shelf=(record,))), read) == Outcome(
        after, effects=(SaveShelf(shelf), CloseWindow())
    )
