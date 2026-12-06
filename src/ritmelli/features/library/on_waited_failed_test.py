from ritmelli.features.autoplay.ops.look_again import look_again
from ritmelli.features.autoplay.state import AutoplayState, TempoAsked, VideoTempo
from ritmelli.features.library.on_waited import waited
from ritmelli.features.library.state import AnalysisAsked, LibraryState, Record, Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait, Waited

VIDEO = "youtube:deck0000001"
MINE = Record("r1", "Mine", 200.0, None, None, None, "2026-01-01")
SIMILAR = Entry("q1", "youtube:similar0001", "One", 180.0, similar=True)
AGAIN = Waited(Wait(600.0, lane="library.failed:r1"), "2026-01-01T00:10:41+00:00")


def test_the_last_chosen_record_is_asked_again_as_soon_as_its_600_s_end() -> None:
    queue = QueueState(items=(Entry("q0", "shelf:r1", "Mine", 200.0), SIMILAR))
    deck = PlaybackState(Track(VIDEO, "Deck", 240.0), "playing")
    measured = (VideoTempo(VIDEO, Tempo(118.0, 120.0)),)
    autoplay = AutoplayState(analyzed=measured, settled=True)
    freed = State().put(deck).put(queue).put(autoplay).put(LibraryState(shelf=(MINE,)))
    failed = freed.put(LibraryState(shelf=(MINE,), analyzed=("r1",)))
    assert waited(failed, AGAIN) == Outcome(freed, events=(TempoAsked(),))
    look = Wait(1.0, lane="autoplay.tempo")
    assert look_again(freed) == Outcome(
        freed, effects=(look,), events=(AnalysisAsked(MINE),)
    )
