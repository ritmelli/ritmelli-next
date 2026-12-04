from ritmelli.features.playback.on_swap_asked import swap_asked
from ritmelli.features.playback.state import SwapAsked
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import FindAudio


def test_the_file_is_found_in_a_lane_of_its_own_and_leaves_a_load_in_course() -> None:
    find = FindAudio("two", lane="playback.swap")
    assert swap_asked(State(), SwapAsked("two")) == Outcome(State(), effects=(find,))
