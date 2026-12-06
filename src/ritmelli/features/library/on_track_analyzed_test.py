from dataclasses import replace

import pytest

from ritmelli.features.autoplay.ops.unmeasured import unmeasured
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.on_track_analyzed import track_analyzed
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import NextChanged, TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import AnalyzeTrack, TrackAnalyzed
from ritmelli.storage.effects import DeleteAudio, FindAudio, SaveShelf

ONE = Record("r1", "One", 200.0, None, None, None, "2000-01-01T00:00:00", lufs=-14.2)
TWO = Record("r2", "Two", 180.0, None, None, None, "2000-01-01T00:00:00")
ANALYZE = AnalyzeTrack("r1", "memory:shelf:r1", lane="library.analyze")
ANALYZING = LibraryState(shelf=(ONE, TWO), analyzed=("r3",), analyzing="r1")
DECK = PlaybackState(Track("shelf:r2", "Two"), "playing")
ON_AIR = State().put(DECK).put(QueueState()).put(TransitionState())


@pytest.mark.parametrize(
    ("answer", "measured"),
    [
        (
            TrackAnalyzed(ANALYZE, -9.5, 98.0, 100.0),
            replace(ONE, lufs=-9.5, tempo=Tempo(98.0, 100.0)),
        ),
        (
            TrackAnalyzed(ANALYZE, None, None, 100.0),
            replace(ONE, tempo=Tempo(None, 100.0)),
        ),
    ],
)
def test_the_answer_goes_to_the_record_asked_with_another_one_on_the_deck(
    answer: TrackAnalyzed, measured: Record
) -> None:
    queued = Entry("q1", "shelf:r1", "One")
    start = ON_AIR.put(ANALYZING).put(QueueState(items=(queued,)))
    shelf = (measured, TWO)
    done = replace(ANALYZING, shelf=shelf, analyzed=("r3", "r1"), analyzing=None)
    queue = QueueState(items=(replace(queued, tempo=measured.tempo),))
    assert track_analyzed(start, answer) == Outcome(
        start.put(done).put(queue), effects=(SaveShelf(shelf),)
    )


@pytest.mark.parametrize(
    ("left", "autoplay"),
    [(180.0, AutoplayState()), (30.0, AutoplayState(settled=True, counted="shelf:r2"))],
)
def test_the_record_on_the_deck_listened_or_settled_meanwhile_is_asked_next(
    left: float, autoplay: AutoplayState
) -> None:
    listened = replace(ANALYZING, listen_ref="shelf:r2", listen_left=left)
    start = ON_AIR.put(listened).put(autoplay)
    measured = replace(ONE, lufs=-9.5, tempo=Tempo(98.0, 100.0))
    asked = replace(
        listened, shelf=(measured, TWO), analyzed=("r3", "r1"), analyzing="r2"
    )
    find = FindAudio("r2", lane="library.analyze")
    assert track_analyzed(start, TrackAnalyzed(ANALYZE, -9.5, 98.0, 100.0)) == Outcome(
        start.put(asked), effects=(SaveShelf((measured, TWO)), find)
    )


def test_an_answer_for_a_record_that_left_the_shelf_deletes_its_file() -> None:
    left = replace(ANALYZING, shelf=(TWO,), listen_ref="shelf:r2", listen_left=180.0)
    start = ON_AIR.put(left)
    done = replace(left, analyzed=("r3", "r1"), analyzing="r2")
    find = FindAudio("r2", lane="library.analyze")
    assert track_analyzed(start, TrackAnalyzed(ANALYZE, -9.5, 98.0, 100.0)) == Outcome(
        start.put(done), effects=(DeleteAudio("r1", in_use=False), find)
    )
    idle = start.put(PlaybackState())
    assert track_analyzed(idle, TrackAnalyzed(ANALYZE, -9.5, 98.0, 100.0)) == Outcome(
        idle.put(replace(done, analyzing=None)),
        effects=(DeleteAudio("r1", in_use=False),),
    )


def test_the_tempo_of_the_record_on_the_deck_orders_the_similar_entries() -> None:
    fast = Entry("q1", "youtube:fast0000001", "Fast", 200.0, similar=True)
    near = Entry("q2", "youtube:near0000001", "Near", 200.0, similar=True)
    tempos = (VideoTempo(near.ref, Tempo(121.0, 121.0)),)
    two = replace(TWO, id="two00000001", youtube_id="two00000001")
    analyzing = LibraryState(shelf=(ONE, two), analyzing=two.id)
    track = Track(f"shelf:{two.id}", "Two")
    on_deck = ON_AIR.put(PlaybackState(track, "playing"))
    start = on_deck.put(analyzing).put(AutoplayState(analyzed=tempos))
    start = start.put(QueueState(items=(fast, near)))
    measured = (ONE, replace(two, tempo=Tempo(118.0, 120.0)))
    done = LibraryState(shelf=measured, analyzed=(two.id,))
    deck = PlaybackState(replace(track, tempo=measured[1].tempo), "playing")
    items = (replace(near, tempo=tempos[0].tempo), fast)
    asked = AnalyzeTrack(two.id, f"memory:shelf:{two.id}", lane="library.analyze")
    answer = TrackAnalyzed(asked, None, 118.0, 120.0)
    assert track_analyzed(start, answer) == Outcome(
        start.put(done).put(QueueState(items=items)).put(deck),
        effects=(SaveShelf(measured),),
        events=(NextChanged(),),
    )
    gone = start.put(replace(analyzing, shelf=(ONE,)))
    heard = (*tempos, VideoTempo(f"youtube:{two.id}", measured[1].tempo))
    left = gone.put(LibraryState(shelf=(ONE,), analyzed=(two.id,)))
    late = track_analyzed(gone, answer)
    assert late == Outcome(
        left.put(AutoplayState(analyzed=heard)).put(QueueState(items=items)).put(deck),
        effects=(DeleteAudio(two.id, in_use=True),),
        events=(NextChanged(),),
    )
    assert unmeasured(late.state) == {fast.ref: 200.0}
