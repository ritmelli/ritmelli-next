from typing import Literal

import pytest

from ritmelli.audio.effects import MarkDeck, Plan
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry
from ritmelli.features.transition.on_deck_changed import deck_changed
from ritmelli.features.transition.on_deck_changed_test import EMPTY_QUEUE, MOVED, PLAN
from ritmelli.features.transition.state import Armed, DeckChanged, TransitionState
from ritmelli.kernel import Outcome, State

TWO = Track("mock:two", "Two")
TWO_ARMED = Armed(Entry("q2", "mock:two", "Two"), PLAN)
OVERLAP = TransitionState(done=PLAN, stage="overlap", armed=TWO_ARMED)


@pytest.mark.parametrize(
    ("status", "event", "done"),
    [("playing", MOVED, None), ("paused", DeckChanged(moved=False), PLAN)],
)
def test_the_track_that_came_on_air_keeps_the_overlap_and_a_move_clears_done(
    status: Literal["playing", "paused"], event: DeckChanged, done: Plan | None
) -> None:
    state = State().put(PlaybackState(TWO, status)).put(OVERLAP)
    overlap = TransitionState(done=done, stage="overlap", armed=TWO_ARMED)
    assert deck_changed(state, event) == Outcome(state.put(overlap))


def test_another_track_takes_the_transition_out_of_the_overlap_and_is_marked() -> None:
    three = Track("mock:three", "Three", 200.0)
    state = EMPTY_QUEUE.put(PlaybackState(three, "playing")).put(OVERLAP)
    mark = MarkDeck(20.0, lane="transition.mark")
    assert deck_changed(state, MOVED) == Outcome(
        state.put(TransitionState(stage="waiting", armed=TWO_ARMED)), effects=(mark,)
    )


def test_a_stopped_deck_takes_the_transition_out_of_the_overlap_to_idle() -> None:
    state = EMPTY_QUEUE.put(PlaybackState()).put(OVERLAP)
    assert deck_changed(state, MOVED) == Outcome(
        state.put(TransitionState(armed=TWO_ARMED))
    )
