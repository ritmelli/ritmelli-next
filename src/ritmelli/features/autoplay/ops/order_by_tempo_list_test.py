from ritmelli.features.autoplay.ops.order_by_tempo import order_by_tempo
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import Hit, Similar


def test_a_pasted_live_link_in_the_queue_drops_its_video_from_the_radio_list() -> None:
    link = "youtube:https://www.youtube.com/live/abcdefghijk?si=deck"
    live = Entry("q1", link, "Live", video="abcdefghijk")
    other = Entry("q2", "youtube:ccccccccccc", "Other", similar=True)
    found = (
        Similar(Hit("youtube:abcdefghijk", "Set", 200.0, None, None), "song"),
        Similar(Hit("youtube:ccccccccccc", "Other", 200.0, None, None), "song"),
    )
    start = State().put(QueueState(items=(live, other))).put(AutoplayState(found=found))
    assert order_by_tempo(start).state[AutoplayState].found == (found[1],)
