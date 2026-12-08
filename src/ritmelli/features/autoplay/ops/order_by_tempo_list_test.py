import pytest

from ritmelli.features.autoplay.ops.order_by_tempo import order_by_tempo
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import Hit, Similar

LINK = "youtube:https://www.youtube.com/live/abcdefghijk?si=deck"
LIVE = Entry("q1", LINK, "Live", video="abcdefghijk")


def test_a_pasted_live_link_in_the_queue_drops_its_video_from_the_radio_list() -> None:
    other = Entry("q2", "youtube:ccccccccccc", "Other", similar=True)
    found = (
        Similar(Hit("youtube:abcdefghijk", "Set", 200.0, None, None), "song"),
        Similar(Hit("youtube:ccccccccccc", "Other", 200.0, None, None), "song"),
    )
    start = State().put(QueueState(items=(LIVE, other))).put(AutoplayState(found=found))
    assert order_by_tempo(start).state[AutoplayState].found == (found[1],)


@pytest.mark.parametrize("on_shelf", [False, True])
def test_similar_entries_climb_from_the_tempo_of_a_queued_live_link(
    on_shelf: bool,
) -> None:
    slow = Entry("s1", "youtube:slow0000001", "Slow", 200.0, similar=True)
    near = Entry("s2", "youtube:near0000001", "Near", 200.0, similar=True)
    tempos = (
        VideoTempo(slow.ref, Tempo(140.0, 140.0)),
        VideoTempo(near.ref, Tempo(121.0, 121.0)),
    )
    end = Tempo(118.0, 120.0)
    shelf = (Record("r1", "Live", 180.0, "abcdefghijk", None, None, "", tempo=end),)
    measured = tempos if on_shelf else (*tempos, VideoTempo("youtube:abcdefghijk", end))
    library = LibraryState(shelf=shelf if on_shelf else ())
    start = (
        State()
        .put(QueueState(items=(LIVE, slow, near)))
        .put(AutoplayState(analyzed=measured))
        .put(library)
    )
    ordered = [each.qid for each in order_by_tempo(start).state[QueueState].items]
    assert ordered == ["q1", "s2", "s1"]
