from ritmelli.features.autoplay.on_similar_found import similar_found
from ritmelli.features.autoplay.on_similar_found_test import ASKED, similar
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import SimilarFound


def test_an_answer_for_a_video_the_deck_left_for_a_chosen_one_is_dropped() -> None:
    answer = SimilarFound(ASKED, (similar("new00000000"),))
    video = State().put(PlaybackState(Track("youtube:chosen00001", "Chosen")))
    assert similar_found(video, answer).state[QueueState].items == ()
