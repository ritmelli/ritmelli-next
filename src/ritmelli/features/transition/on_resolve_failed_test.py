from collections.abc import Callable
from typing import Literal

import pytest

from ritmelli.audio.effects import LoadDeck, PrepareTransition, TransitionFailed
from ritmelli.features.transition.on_audio_missing import audio_missing
from ritmelli.features.transition.on_deck_changed_test import PLAN
from ritmelli.features.transition.on_resolve_failed import resolve_failed
from ritmelli.features.transition.on_transition_failed import transition_failed
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Event, Outcome, Result, State
from ritmelli.sources.effects import Resolve, ResolveFailed
from ritmelli.storage.effects import AudioMissing, FindAudio

REFUSED = ResolveFailed(Resolve("mock:refuse", lane="transition.next"), "refused")
MISSING = AudioMissing(FindAudio("r2", lane="transition.next"))
BROKEN = PrepareTransition(LoadDeck("memory:broken", 0.0, False, None))


@pytest.mark.parametrize(
    ("react", "event", "stage"),
    [
        (resolve_failed, REFUSED, "finding"),
        (audio_missing, MISSING, "finding"),
        (transition_failed, TransitionFailed(BROKEN, "broken"), "planning"),
    ],
)
def test_a_failed_lookup_or_plan_lets_the_track_end_with_no_transition(
    react: Callable[[State, Event], Outcome[Result]],
    event: Event,
    stage: Literal["finding", "planning"],
) -> None:
    state = State().put(TransitionState(done=PLAN, stage=stage, qid="q2"))
    assert react(state, event) == Outcome(state.put(TransitionState(done=PLAN)))


def test_a_failure_that_comes_after_the_transition_left_its_stage_does_nothing() -> (
    None
):
    state = State().put(TransitionState(stage="waiting"))
    assert resolve_failed(state, REFUSED) == Outcome(state)
