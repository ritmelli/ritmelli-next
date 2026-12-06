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
HEARD = Tempo(118.0, 120.0)
DECK = PlaybackState(Track("youtube:deck0000001", "Deck", 240.0, tempo=HEARD), "paused")
ONE = Entry("q1", "youtube:similar0001", "One", 180.0, similar=True)
TWO = Entry("q2", "youtube:similar0002", "Two", 200.0, similar=True, kind="song")
BEFORE = (VideoTempo("youtube:deck0000001", HEARD),)
MEASURING = AutoplayState(
    analyzed=BEFORE, analyzing=ONE.ref, analyzing_duration=ONE.duration, settled=True
)
ANALYZE = AnalyzeTrack(ONE.ref, "https://a.example/s", 180.0, lane=LANE)
ON_DECK = State().put(DECK).put(TransitionState())
BOTH = ON_DECK.put(QueueState(items=(ONE, TWO))).put(MEASURING)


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
    analyzed = (*BEFORE, VideoTempo(ONE.ref, Tempo(120.47, None)))
    after = replace(
        MEASURING,
        analyzed=analyzed,
        analyzing=TWO.ref if asked else None,
        analyzing_duration=TWO.duration if asked else None,
    )
    queue = QueueState(items=(replace(ONE, tempo=analyzed[-1].tempo), *items[1:]))
    answer = TrackAnalyzed(ANALYZE, None, 120.47, None)
    done = start.put(after).put(queue)
    saved = SaveTempos(analyzed)
    assert track_analyzed(start, answer) == Outcome(done, effects=(saved, *asked))


def test_a_tempo_out_of_reach_goes_after_the_one_not_measured_yet() -> None:
    tempo = Tempo(140.0, None)
    analyzed = (*BEFORE, VideoTempo(ONE.ref, tempo))
    measuring = replace(
        MEASURING, analyzed=analyzed, analyzing=TWO.ref, analyzing_duration=TWO.duration
    )
    after = BOTH.put(QueueState(items=(TWO, replace(ONE, tempo=tempo)))).put(measuring)
    answer = TrackAnalyzed(ANALYZE, None, 140.0, None)
    saved = SaveTempos((BEFORE[0], analyzed[-1]))
    asked, changed = (saved, Resolve(TWO.ref, lane=LANE)), (NextChanged(),)
    assert track_analyzed(BOTH, answer) == Outcome(after, effects=asked, events=changed)


def test_a_failure_keeps_the_video_for_ten_minutes_and_asks_the_next() -> None:
    analyzed = (*BEFORE, VideoTempo(ONE.ref, None))
    measuring = replace(
        MEASURING, analyzed=analyzed, analyzing=TWO.ref, analyzing_duration=TWO.duration
    )
    after = BOTH.put(measuring)
    again = Wait(600.0, lane=f"autoplay.failed:{ONE.ref}")
    asked = (Resolve(TWO.ref, lane=LANE), again)
    failed = AnalysisFailed(ANALYZE, "RuntimeError: ffmpeg did not exit with code 0: 1")
    assert analysis_failed(BOTH, failed) == Outcome(after, effects=asked)
    gone = ResolveFailed(Resolve(ONE.ref, lane=LANE), "Video unavailable")
    assert resolve_failed(BOTH, gone) == Outcome(after, effects=asked)


def test_a_child_stopped_by_the_prepare_keeps_its_video_while_planning() -> None:
    planning = BOTH.put(TransitionState(stage="planning"))
    stopped = AnalysisFailed(ANALYZE, "stopped")
    again = (Wait(1.0, lane=LANE),)
    assert analysis_failed(planning, stopped) == Outcome(planning, effects=again)
