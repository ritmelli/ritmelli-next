from dataclasses import replace

from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.queue.ops.add_similar import add_similar
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import Hit, Similar

MINE = Entry("q1", "mock:one", "One")
TRACKS = (
    Similar(Hit("youtube:aaaaaaaaaaa", "A", 200.0, "Channel A", "https://a"), "upload"),
    Similar(Hit("youtube:bbbbbbbbbbb", "B", 300.0, "Channel B", "https://b"), None),
)
ADDED = (
    Entry(
        "q4",
        "youtube:aaaaaaaaaaa",
        "A",
        200.0,
        "Channel A",
        "https://a",
        similar=True,
        kind="upload",
    ),
    Entry(
        "q5", "youtube:bbbbbbbbbbb", "B", 300.0, "Channel B", "https://b", similar=True
    ),
)


def test_each_similar_track_goes_to_the_end_with_its_kind_and_measured_tempo() -> None:
    tempo = Tempo(127.46, None)
    heard = State().put(AutoplayState(analyzed=(VideoTempo(ADDED[0].ref, tempo),)))
    start = heard.put(QueueState(items=(MINE,), next_qid=4))
    added = (replace(ADDED[0], tempo=tempo), ADDED[1])
    after = QueueState(items=(MINE, *added), next_qid=6)
    assert add_similar(start, TRACKS) == heard.put(after)


def test_with_shuffle_on_each_also_goes_to_the_end_of_the_built_order() -> None:
    queue = QueueState(items=(MINE,), shuffle=True, built_order=("q1",), next_qid=4)
    after = QueueState(
        items=(MINE, *ADDED), shuffle=True, built_order=("q1", "q4", "q5"), next_qid=6
    )
    assert add_similar(State().put(queue), TRACKS) == State().put(after)
