from dataclasses import replace

import pytest

from ritmelli.features.autoplay.on_tempo_asked import tempo_asked
from ritmelli.features.autoplay.on_track_analyzed import track_analyzed
from ritmelli.features.autoplay.state import AutoplayState, TempoAsked, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import NextChanged, TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import AnalyzeTrack, TrackAnalyzed
from ritmelli.sources.effects import Resolve
from ritmelli.storage.effects import SaveTempos

VIDEO = "youtube:deck0000001"
ADDED = Entry("q1", "youtube:queued00001", "Queued", 200.0)
MEASURED = (VideoTempo(VIDEO, None),)
DECK = PlaybackState(Track(VIDEO, "Deck", 240.0), "playing")
START = State().put(DECK).put(QueueState(items=(ADDED,)))
LOADING = PlaybackState(DECK.track, "loading", starting=True)


def test_an_entry_added_once_the_measures_ended_is_measured_at_once() -> None:
    start = START.put(AutoplayState(analyzed=MEASURED, settled=True))
    after = AutoplayState(
        analyzed=MEASURED,
        analyzing=ADDED.ref,
        analyzing_duration=ADDED.duration,
        settled=True,
    )
    resolve = Resolve(ADDED.ref, lane="autoplay.tempo")
    assert tempo_asked(start, TempoAsked()) == Outcome(
        start.put(after), effects=(resolve,)
    )


@pytest.mark.parametrize(
    "start",
    [
        START.put(AutoplayState()),
        START.put(AutoplayState(analyzing=VIDEO, settled=True)),
        START.put(AutoplayState(settled=True)).put(LOADING),
    ],
)
def test_before_the_wait_ends_with_a_measure_in_flight_or_a_load_nothing_is_asked(
    start: State,
) -> None:
    assert tempo_asked(start, TempoAsked()) == Outcome(start)


def test_the_video_of_a_record_deleted_on_the_deck_is_measured_and_followed() -> None:
    video, heard = "youtube:gone0000001", Tempo(100.0, 100.0)
    far, near = (
        Entry(qid, f"youtube:{qid:0<11}", qid, 200.0, similar=True, tempo=Tempo(b, b))
        for qid, b in (("far", 140.0), ("near", 102.0))
    )
    measured = tuple(VideoTempo(each.ref, each.tempo) for each in (far, near))
    track = Track("shelf:gone0000001", "Gone", 200.0)
    autoplay = AutoplayState(analyzed=measured, settled=True)
    queue = QueueState(items=(far, near))
    on_deck = State().put(PlaybackState(track, "playing")).put(TransitionState())
    start = on_deck.put(queue).put(autoplay)
    asked = start.put(replace(autoplay, analyzing=video, analyzing_duration=200.0))
    resolve = Resolve(video, lane="autoplay.tempo")
    assert tempo_asked(start, TempoAsked()) == Outcome(asked, effects=(resolve,))
    analyze = AnalyzeTrack(video, "https://a.example/s", 200.0, lane="autoplay.tempo")
    done = replace(autoplay, analyzed=(*measured, VideoTempo(video, heard)))
    deck = PlaybackState(replace(track, tempo=heard), "playing")
    after = start.put(done).put(deck).put(QueueState(items=(near, far)))
    answer = TrackAnalyzed(analyze, None, 100.0, 100.0)
    assert track_analyzed(asked, answer) == Outcome(
        after, effects=(SaveTempos(done.analyzed),), events=(NextChanged(),)
    )
