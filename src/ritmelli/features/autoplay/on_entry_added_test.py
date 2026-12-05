import pytest

from ritmelli.features.autoplay.on_entry_added import entry_added
from ritmelli.features.autoplay.state import AutoplayState, EntryAdded, VideoTempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolve

VIDEO = "youtube:deck0000001"
ADDED = Entry("q1", "youtube:queued00001", "Queued", 200.0)
MEASURED = (VideoTempo(VIDEO, None),)
DECK = PlaybackState(Track(VIDEO, "Deck", 240.0), "playing")
START = State().put(DECK).put(QueueState(items=(ADDED,)))


def test_an_entry_added_once_the_measures_ended_is_measured_at_once() -> None:
    start = START.put(AutoplayState(analyzed=MEASURED, settled=True))
    after = AutoplayState(analyzed=MEASURED, analyzing=ADDED.ref, settled=True)
    resolve = Resolve(ADDED.ref, lane="autoplay.tempo")
    assert entry_added(start, EntryAdded()) == Outcome(
        start.put(after), effects=(resolve,)
    )


@pytest.mark.parametrize(
    "autoplay",
    [
        AutoplayState(),
        AutoplayState(analyzing=VIDEO, settled=True),
    ],
)
def test_before_the_wait_ends_or_with_a_measure_in_flight_nothing_is_asked(
    autoplay: AutoplayState,
) -> None:
    start = START.put(autoplay)
    assert entry_added(start, EntryAdded()) == Outcome(start)
