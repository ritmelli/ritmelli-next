from ritmelli.features.autoplay.autoplay import Autoplay
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import NextChanged
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import FindSimilar, Resolve
from ritmelli.storage.effects import SaveSettings
from ritmelli.testing import run

MINE = Entry("q1", "mock:one", "One")
SIMILAR = Entry("q2", "mock:two", "Two", similar=True)
QUEUE = QueueState(items=(SIMILAR, MINE))
VIDEO = "youtube:abcdefghijk"
ASKED = FindSimilar(VIDEO, 50, 60.0, 600.0, lane="autoplay.similar")


def test_off_takes_the_similar_entries_out_and_saves_it_off() -> None:
    start = State().put(QUEUE).put(AutoplayState(refused=("mock:gone",)))
    assert run(start, Autoplay(on=False)) == Outcome(
        State()
        .put(QueueState(items=(MINE,)))
        .put(AutoplayState(on=False, refused=("mock:gone",))),
        effects=(SaveSettings("autoplay.on", False),),
        events=(NextChanged(),),
    )


def test_on_keeps_the_queue_saves_it_on_and_measures_a_track_past_its_wait() -> None:
    on = (Autoplay.EXAMPLE or {}).get("on")
    assert isinstance(on, bool)
    deck = PlaybackState(Track(VIDEO, "Video", 240.0), "paused")
    start = State().put(QUEUE).put(deck).put(AutoplayState(on=False, settled=True))
    measured = Resolve(VIDEO, lane="autoplay.tempo")
    assert run(start, Autoplay(on)) == Outcome(
        start.put(
            AutoplayState(analyzing=VIDEO, analyzing_duration=240.0, settled=True)
        ),
        effects=(SaveSettings("autoplay.on", True), ASKED, measured),
    )


def test_on_while_on_asks_for_the_similar_tracks_of_the_video_on_the_deck() -> None:
    deck = PlaybackState(Track(VIDEO, "Video"), "playing")
    start = State().put(QUEUE).put(deck)
    assert run(start, Autoplay(on=True)) == Outcome(
        start.put(AutoplayState()),
        effects=(SaveSettings("autoplay.on", True), ASKED),
    )
