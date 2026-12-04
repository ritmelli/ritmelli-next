from ritmelli.audio.effects import ArmTransition, DeckHandedOver
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.on_deck_changed_test import PLAN
from ritmelli.features.transition.on_deck_handed_over import deck_handed_over
from ritmelli.features.transition.state import Armed, TransitionState
from ritmelli.kernel import Outcome, State


def test_a_handover_of_another_arm_changes_nothing() -> None:
    three = Entry("q3", "mock:three", "Three")
    armed = TransitionState(
        coming=PLAN, stage="armed", qid="q3", armed=Armed(three, PLAN)
    )
    state = State().put(PlaybackState(Track("mock:one", "One"), "playing"))
    state = state.put(QueueState(items=(three,))).put(armed)
    handed = DeckHandedOver(ArmTransition("q2"), 9, 0.5, 235.0)
    assert deck_handed_over(state, handed) == Outcome(state)
