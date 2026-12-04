from dataclasses import replace

from ritmelli.audio.effects import DropTransition
from ritmelli.features.playback.state import Anchor, PlaybackState
from ritmelli.features.transition.on_deck_changed import deck_changed
from ritmelli.features.transition.on_deck_changed_test import ARMED, MOVED, ONE, PLAN
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State


def test_a_load_drops_what_was_armed_and_clears_both_plans_until_it_starts() -> None:
    loading = PlaybackState(ONE, "loading", anchor=Anchor(0, 0.0), starting=True)
    state = State().put(loading).put(replace(ARMED, done=PLAN))
    assert deck_changed(state, MOVED) == Outcome(
        state.put(TransitionState(armed=ARMED.armed)), effects=(DropTransition(),)
    )
