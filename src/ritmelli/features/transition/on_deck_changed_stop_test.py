from ritmelli.audio.effects import DropTransition
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.transition.on_deck_changed import deck_changed
from ritmelli.features.transition.on_deck_changed_test import ARMED, MOVED
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State


def test_a_stop_with_the_transition_armed_leaves_nothing_armed() -> None:
    state = State().put(PlaybackState()).put(ARMED)
    assert deck_changed(state, MOVED) == Outcome(
        state.put(TransitionState()), effects=(DropTransition(),)
    )
