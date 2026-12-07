from ritmelli.features.queue.move import Move
from ritmelli.features.queue.similar_list_test import ASKED, LISTED
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.testing import run


def test_a_move_brings_a_clip_of_the_list_and_asks_its_album_track() -> None:
    mine = (Entry("q1", "mock:one", "One"), Entry("q2", "mock:two", "Two"))
    done = run(LISTED.put(QueueState(mine, next_qid=3)), Move("q2", 0))
    assert done.events[-1] == ASKED
