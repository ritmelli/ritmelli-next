from dataclasses import replace

import pytest

from ritmelli.features.autoplay.on_resolved import resolved
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import NextChanged
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import AnalyzeTrack
from ritmelli.sources.effects import Resolve, Resolved

LANE = "autoplay.tempo"
LINK = "youtube:https://soundcloud.com/artist/track"
TEMPO = Tempo(124.0, 126.0)
SITE = "youtube:1234567890"
ASKED = AutoplayState(analyzing=LINK, analyzing_duration=240.0, settled=True)
FOUND = Resolved(Resolve(LINK, lane=LANE), "https://a.example/s", "1234567890")
SLOW = Entry("q1", "youtube:slowslow001", "Slow", 200.0, similar=True)
NEAR = Entry("q2", "youtube:nearnear001", "Near", 200.0, similar=True)
MEASURED = (
    VideoTempo(SLOW.ref, Tempo(100.0, 100.0)),
    VideoTempo(NEAR.ref, Tempo(125.0, 125.0)),
)
SAVED = Record("1234567890", "Track", 240.0, "1234567890", None, None, "", tempo=TEMPO)


def test_the_stream_of_a_link_is_analyzed_by_the_id_its_site_gives() -> None:
    start = State().put(ASKED)
    analyze = AnalyzeTrack(SITE, "https://a.example/s", 240.0, lane=LANE)
    assert resolved(start, FOUND) == Outcome(start, effects=(analyze,))


@pytest.mark.parametrize(
    ("library", "analyzed"),
    [
        (LibraryState(), (*MEASURED, VideoTempo(SITE, TEMPO))),
        (LibraryState(shelf=(SAVED,)), MEASURED),
    ],
)
def test_a_link_takes_the_tempo_its_id_has_and_the_queue_follows_it(
    library: LibraryState, analyzed: tuple[VideoTempo, ...]
) -> None:
    deck = PlaybackState(Track(LINK, "Link", 240.0), "playing")
    start = State().put(deck).put(library).put(QueueState(items=(SLOW, NEAR)))
    after = AutoplayState(analyzed=(*analyzed, VideoTempo(LINK, TEMPO)), settled=True)
    ordered = start.put(QueueState(items=(NEAR, SLOW))).put(after)
    asked = start.put(replace(ASKED, analyzed=analyzed))
    assert resolved(asked, FOUND) == Outcome(ordered, events=(NextChanged(),))
