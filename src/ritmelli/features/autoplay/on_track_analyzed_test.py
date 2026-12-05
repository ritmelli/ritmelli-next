from dataclasses import replace

import pytest

from ritmelli.features.autoplay.on_analysis_failed import analysis_failed
from ritmelli.features.autoplay.on_resolve_failed import resolve_failed
from ritmelli.features.autoplay.on_track_analyzed import track_analyzed
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import NextChanged, TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import AnalysisFailed, AnalyzeTrack, TrackAnalyzed
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import Resolve, ResolveFailed
from ritmelli.storage.effects import SaveTempos

LANE = "autoplay.tempo"
DECK = PlaybackState(Track("youtube:deck0000001", "Deck", 240.0), "paused")
ONE = Entry("q1", "youtube:similar0001", "One", 180.0, similar=True)
TWO = Entry("q2", "youtube:similar0002", "Two", 200.0, similar=True)
BEFORE = (
    VideoTempo("youtube:deck0000001", Tempo(118.0, 120.0)),
    VideoTempo("youtube:failed00001", None),
)
MEASURING = AutoplayState(analyzed=BEFORE, analyzing=ONE.ref)
ANALYZE = AnalyzeTrack(ONE.ref, "https://a.example/s", 180.0, lane=LANE)
BOTH = State().put(DECK).put(QueueState(items=(ONE, TWO))).put(MEASURING)


@pytest.mark.parametrize(
    ("deck", "items", "asked"),
    [
        (DECK, (ONE, TWO), (Resolve(TWO.ref, lane=LANE),)),
        (DECK, (ONE,), ()),
        (PlaybackState(), (ONE, TWO), ()),
    ],
)
def test_the_tempo_is_kept_and_saved_and_the_next_video_asked_with_a_track_on_deck(
    deck: PlaybackState, items: tuple[Entry, ...], asked: tuple[Resolve, ...]
) -> None:
    start = BOTH.put(deck).put(QueueState(items=items))
    now = VideoTempo(ONE.ref, Tempo(120.47, None))
    after = AutoplayState(analyzed=(*BEFORE, now), analyzing=TWO.ref if asked else None)
    saved = SaveTempos((BEFORE[0], now))
    answer = TrackAnalyzed(ANALYZE, None, 120.47, None)
    assert track_analyzed(start, answer) == Outcome(start.put(after), (saved, *asked))


def test_a_tempo_out_of_reach_goes_after_the_one_not_measured_yet() -> None:
    analyzed = (*BEFORE, VideoTempo(ONE.ref, Tempo(140.0, None)))
    measuring = AutoplayState(analyzed=analyzed, analyzing=TWO.ref)
    after = BOTH.put(QueueState(items=(TWO, ONE))).put(measuring)
    answer = TrackAnalyzed(ANALYZE, None, 140.0, None)
    saved = SaveTempos((BEFORE[0], analyzed[-1]))
    asked, changed = (saved, Resolve(TWO.ref, lane=LANE)), (NextChanged(),)
    assert track_analyzed(BOTH, answer) == Outcome(after, effects=asked, events=changed)


def test_a_failure_keeps_the_video_for_ten_minutes_and_asks_the_next() -> None:
    analyzed = (*BEFORE, VideoTempo(ONE.ref, None))
    after = BOTH.put(AutoplayState(analyzed=analyzed, analyzing=TWO.ref))
    asked = (Resolve(TWO.ref, lane=LANE), Wait(600.0, lane="autoplay.failed"))
    failed = AnalysisFailed(ANALYZE, "RuntimeError: ffmpeg did not exit with code 0: 1")
    assert analysis_failed(BOTH, failed) == Outcome(after, effects=asked)
    gone = ResolveFailed(Resolve(ONE.ref, lane=LANE), "Video unavailable")
    assert resolve_failed(BOTH, gone) == Outcome(after, effects=asked)


def test_a_child_stopped_by_the_prepare_leaves_the_video_for_the_next_look() -> None:
    planning = BOTH.put(TransitionState(stage="planning"))
    after = planning.put(replace(MEASURING, analyzing=None))
    stopped = AnalysisFailed(ANALYZE, "stopped")
    again = (Wait(1.0, lane=LANE),)
    assert analysis_failed(planning, stopped) == Outcome(after, effects=again)
