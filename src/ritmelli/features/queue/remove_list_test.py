from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.queue.enqueue import Enqueue
from ritmelli.features.queue.remove import Remove
from ritmelli.features.queue.similar_list_test import LISTED, listed
from ritmelli.features.queue.state import QueueState
from ritmelli.testing import run


def test_a_listed_track_a_person_queued_does_not_come_back_once_removed() -> None:
    start = LISTED.put(AutoplayState(found=(listed("aa"), listed("xx"))))
    mine = Enqueue(youtube_id="xx000000000", title="xx", duration=200.0)
    queued = run(start, mine).state
    left = run(queued, Remove(queued[QueueState].items[0].qid)).state
    assert [each.title for each in left[QueueState].items] == ["aa"]
