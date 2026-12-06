from ritmelli.features.autoplay.on_track_analyzed import track_analyzed
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import AnalysisAsked, LibraryState, Record, Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import AnalyzeTrack, TrackAnalyzed
from ritmelli.ports.clock.effects import Wait

LANE = "autoplay.tempo"
VIDEO = "youtube:deck0000001"
MINE = Record("r1", "Mine", 200.0, None, None, None, "2026-01-01")
SIMILAR = Entry("q1", "youtube:similar0001", "One", 180.0, similar=True)


def test_after_the_deck_the_last_chosen_record_goes_to_the_library() -> None:
    queue = QueueState(items=(Entry("q0", "shelf:r1", "Mine", 200.0), SIMILAR))
    deck = PlaybackState(Track(VIDEO, "Deck", 240.0), "playing")
    shelf = State().put(deck).put(queue).put(LibraryState(shelf=(MINE,)))
    start = shelf.put(TransitionState()).put(AutoplayState(analyzing=VIDEO))
    tempo = Tempo(118.0, 120.0)
    heard = PlaybackState(Track(VIDEO, "Deck", 240.0, tempo=tempo), "playing")
    after = start.put(heard).put(AutoplayState(analyzed=(VideoTempo(VIDEO, tempo),)))
    analyze = AnalyzeTrack(VIDEO, "https://a.example/d", 240.0, lane=LANE)
    answer = TrackAnalyzed(analyze, None, 118.0, 120.0)
    assert track_analyzed(start, answer) == Outcome(
        after, effects=(Wait(1.0, lane=LANE),), events=(AnalysisAsked(MINE),)
    )
