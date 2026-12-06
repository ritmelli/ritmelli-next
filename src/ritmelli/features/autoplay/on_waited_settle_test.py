from ritmelli.features.autoplay.on_waited import waited
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.state import (
    AnalysisAsked,
    DeckSettled,
    LibraryState,
    Record,
)
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait, Waited

RECORD = Record("r2", "Two", 180.0, None, None, None, "2000-01-01T00:00:00")
DECK = PlaybackState(Track("shelf:r2", "Two", 180.0), "playing")
TICK = Waited(Wait(31.0, lane="autoplay.settle"), "2026-01-01T00:00:00+00:00")


def test_at_31_s_the_record_on_the_deck_is_asked_and_the_library_told() -> None:
    start = State().put(DECK).put(LibraryState(shelf=(RECORD,)))
    after = start.put(AutoplayState(settled=True))
    again = Wait(1.0, lane="autoplay.tempo")
    events = (AnalysisAsked(RECORD), DeckSettled())
    assert waited(start, TICK) == Outcome(after, effects=(again,), events=events)
