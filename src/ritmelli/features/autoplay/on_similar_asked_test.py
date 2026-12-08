from dataclasses import replace

import pytest

from ritmelli.features.autoplay.on_similar_asked import similar_asked
from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked, VideoTempo
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import NextChanged
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import FindSimilar

VIDEO = "youtube:abcdefghijk"
DECK = PlaybackState(Track(VIDEO, "Video"), "playing")
QUEUED = State().put(DECK).put(QueueState())
ASKED = FindSimilar(VIDEO, 50, 60.0, 600.0, lane="autoplay.similar")
WAIT = Wait(31.0, lane="autoplay.settle")
MEASURING = AutoplayState(
    analyzing="youtube:similar0001", settled=True, counted="youtube:before00001"
)
NEW_TRACK = SimilarAsked(new_track=True)


def test_a_new_track_waits_again_and_the_measure_in_flight_goes_on() -> None:
    deck = QUEUED.put(MEASURING)
    measuring = AutoplayState(analyzing=MEASURING.analyzing, counted=VIDEO)
    after = deck.put(replace(measuring, asking_similar=True))
    assert similar_asked(deck, NEW_TRACK) == Outcome(after, effects=(ASKED, WAIT))


def test_the_video_of_the_counted_record_started_again_keeps_its_count() -> None:
    counted = replace(MEASURING, counted="shelf:abcdefghijk")
    asking = QUEUED.put(replace(counted, asking_similar=True))
    assert similar_asked(QUEUED.put(counted), NEW_TRACK) == Outcome(asking, (ASKED,))


def test_with_autoplay_off_nothing_is_asked_and_the_wait_still_counts() -> None:
    off = QUEUED.put(AutoplayState(on=False))
    after = QUEUED.put(AutoplayState(on=False, counted=VIDEO))
    assert similar_asked(off, NEW_TRACK) == Outcome(after, effects=(WAIT,))


@pytest.mark.parametrize("settled", [False, True])
def test_a_removed_similar_entry_or_a_clear_keeps_the_measure_and_the_wait(
    settled: bool,
) -> None:
    measuring = AutoplayState(analyzing=MEASURING.analyzing, settled=settled)
    asking = QUEUED.put(replace(measuring, asking_similar=True))
    done = similar_asked(QUEUED.put(measuring), SimilarAsked())
    assert done == Outcome(asking, effects=(ASKED,))


def test_a_record_with_no_video_on_the_deck_orders_the_similar_entries() -> None:
    fast = Entry("q1", "youtube:fast0000001", "Fast", 200.0, similar=True)
    near = Entry("q2", "youtube:near0000001", "Near", 200.0, similar=True)
    tempos = (VideoTempo(near.ref, Tempo(121.0, 121.0)),)
    added = "2026-01-01T00:00:00+00:00"
    record = Record(
        "r1", "Record", 200.0, None, None, None, added, tempo=Tempo(118.0, 120.0)
    )
    deck = PlaybackState(Track("shelf:r1", "Record"), "playing")
    start = State().put(deck).put(LibraryState(shelf=(record,)))
    start = start.put(AutoplayState(analyzed=tempos)).put(
        QueueState(items=(fast, near))
    )
    counted = AutoplayState(analyzed=tempos, counted="shelf:r1")
    assert similar_asked(start, NEW_TRACK) == Outcome(
        start.put(QueueState(items=(near, fast))).put(counted),
        effects=(WAIT,),
        events=(NextChanged(),),
    )
