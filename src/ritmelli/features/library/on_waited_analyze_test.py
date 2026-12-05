from dataclasses import replace

import pytest

from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.on_deck_heard import deck_heard
from ritmelli.features.library.on_waited import waited
from ritmelli.features.library.state import DeckHeard, LibraryState, Record, Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.storage.effects import FindAudio, SaveShelf

ONE = Record("r1", "One", 200.0, None, None, None, "2000-01-01T00:00:00")
SHELF = LibraryState(shelf=(ONE,))
LISTEN = Wait(30.0, lane="library.listen")
MEASURED = LibraryState(shelf=(replace(ONE, tempo=Tempo(None, None)),))


def _start(ref: str, library: LibraryState, transition: TransitionState) -> State:
    playing = PlaybackState(Track(ref, "One"), "playing")
    return State().put(playing).put(library).put(transition)


def test_the_listen_asks_for_the_analysis_and_the_deck_heard_does_not() -> None:
    no_duration = replace(ONE, duration=None)
    heard = deck_heard(
        _start("shelf:r1", LibraryState(shelf=(no_duration,)), TransitionState()),
        DeckHeard("shelf:r1", 0.0, True),
    )
    assert heard.effects == (LISTEN,)
    shelf = (replace(no_duration, plays=1),)
    library = heard.state[LibraryState]
    asked = replace(
        library, shelf=shelf, listen_from=30.0, listen_left=0.0, analyzing="r1"
    )
    find = FindAudio("r1", lane="library.analyze")
    assert waited(heard.state, Waited(LISTEN, "2026-01-01T00:00:00+00:00")) == Outcome(
        heard.state.put(asked), effects=(SaveShelf(shelf), find)
    )


@pytest.mark.parametrize(
    ("ref", "library", "transition"),
    [
        ("shelf:r1", SHELF, TransitionState(stage="planning", qid="q2")),
        ("shelf:r1", replace(SHELF, analyzing="r9"), TransitionState()),
        ("youtube:aaaaaaaaaaa", SHELF, TransitionState()),
        ("shelf:r1", MEASURED, TransitionState()),
    ],
)
def test_no_analysis_while_planning_or_in_flight_off_the_shelf_or_once_measured(
    ref: str, library: LibraryState, transition: TransitionState
) -> None:
    heard = deck_heard(_start(ref, library, transition), DeckHeard(ref, 0.0, True))
    done = waited(heard.state, Waited(LISTEN, "2026-01-01T00:00:00+00:00"))
    assert done.state[LibraryState].analyzing == library.analyzing
    assert [each for each in done.effects if isinstance(each, FindAudio)] == []


def test_no_analysis_while_the_autoplay_measures_a_similar_track() -> None:
    measuring = AutoplayState(analyzing="youtube:similar0001")
    start = _start("shelf:r1", SHELF, TransitionState()).put(measuring)
    heard = deck_heard(start, DeckHeard("shelf:r1", 0.0, True))
    done = waited(heard.state, Waited(LISTEN, "2026-01-01T00:00:00+00:00"))
    assert done.state[LibraryState].analyzing is None
    assert [each for each in done.effects if isinstance(each, FindAudio)] == []
