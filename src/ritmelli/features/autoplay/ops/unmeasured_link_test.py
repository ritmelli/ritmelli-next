from ritmelli.features.autoplay.ops.unmeasured import unmeasured
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State


def test_a_pasted_live_link_with_its_video_is_measured_by_that_video() -> None:
    link = "youtube:https://www.youtube.com/live/abcdefghijk?si=deck"
    live = Entry("q1", link, "Live", 180.0, video="abcdefghijk")
    assert unmeasured(State().put(QueueState(items=(live,)))) == {
        "youtube:abcdefghijk": 180.0
    }
