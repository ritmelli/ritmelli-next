from ritmelli.features.autoplay.on_similar_asked import similar_asked
from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked, VideoTempo
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import NextChanged
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import StopAnalysis
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import FindSimilar

DECK = PlaybackState(Track("youtube:abcdefghijk", "Video"), "playing")
QUEUED = State().put(DECK).put(QueueState())


def test_a_video_on_the_deck_stops_the_measure_in_flight_and_waits() -> None:
    deck = QUEUED.put(AutoplayState(analyzing="youtube:similar0001"))
    asked = FindSimilar("youtube:abcdefghijk", 50, 60.0, 600.0, lane="autoplay.similar")
    stop = StopAnalysis(lane="autoplay.tempo")
    wait = Wait(31.0, lane="autoplay.tempo")
    assert similar_asked(deck, SimilarAsked()) == Outcome(
        deck.put(AutoplayState()), effects=(asked, stop, wait)
    )


def test_with_autoplay_off_nothing_is_asked_and_nothing_waits() -> None:
    off = QUEUED.put(AutoplayState(on=False))
    assert similar_asked(off, SimilarAsked()) == Outcome(off)


def test_a_record_with_no_video_on_the_deck_orders_the_similar_entries() -> None:
    fast = Entry("q1", "youtube:fast0000001", "Fast", 200.0, similar=True)
    near = Entry("q2", "youtube:near0000001", "Near", 200.0, similar=True)
    tempos = (
        VideoTempo(fast.ref, Tempo(140.0, 140.0)),
        VideoTempo(near.ref, Tempo(121.0, 121.0)),
    )
    added = "2026-01-01T00:00:00+00:00"
    record = Record(
        "r1", "Record", 200.0, None, None, None, added, tempo=Tempo(118.0, 120.0)
    )
    deck = PlaybackState(Track("shelf:r1", "Record"), "playing")
    start = State().put(deck).put(LibraryState(shelf=(record,)))
    start = start.put(AutoplayState(analyzed=tempos)).put(
        QueueState(items=(fast, near))
    )
    assert similar_asked(start, SimilarAsked()) == Outcome(
        start.put(QueueState(items=(near, fast))),
        effects=(Wait(31.0, lane="autoplay.tempo"),),
        events=(NextChanged(),),
    )
