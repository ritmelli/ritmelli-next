import pytest

from ritmelli.audio.effects import DropTransition
from ritmelli.features.playback.state import Anchor, PlaybackState
from ritmelli.features.transition.on_deck_changed import deck_changed
from ritmelli.features.transition.on_deck_changed_test import ARMED, MOVED, ONE
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State

LOADING = PlaybackState(ONE, "loading", anchor=Anchor(0, 0.0), starting=True)


@pytest.mark.parametrize("deck", [PlaybackState(), LOADING])
def test_a_stop_or_a_load_with_the_transition_armed_leaves_nothing_armed(
    deck: PlaybackState,
) -> None:
    state = State().put(deck).put(ARMED)
    assert deck_changed(state, MOVED) == Outcome(
        state.put(TransitionState()), effects=(DropTransition(),)
    )
