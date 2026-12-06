from dataclasses import replace

import pytest

from ritmelli.features.autoplay.on_resolved import resolved
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import AnalyzeTrack
from ritmelli.sources.effects import Resolve, Resolved

LANE = "autoplay.tempo"
LINK = "youtube:https://soundcloud.com/artist/track"
STREAM = "https://a.example/s"
TEMPO = Tempo(124.0, 126.0)
BEFORE = (
    VideoTempo("youtube:other000001", Tempo(98.0, 100.0)),
    VideoTempo("youtube:1234567890", TEMPO),
)
DECK = State().put(PlaybackState(Track(LINK, "Link", 240.0), "playing"))
ASKED = AutoplayState(analyzing=LINK, analyzing_duration=240.0, settled=True)
ANALYZE = AnalyzeTrack("youtube:1234567890", STREAM, 240.0, lane=LANE)
READ = AutoplayState(analyzed=(*BEFORE, VideoTempo(LINK, TEMPO)), settled=True)


@pytest.mark.parametrize(
    ("analyzed", "after", "effects"),
    [
        (BEFORE[:1], replace(ASKED, analyzed=BEFORE[:1]), (ANALYZE,)),
        (BEFORE, READ, ()),
    ],
)
def test_a_link_is_analyzed_or_read_by_the_id_its_site_gives(
    analyzed: tuple[VideoTempo, ...],
    after: AutoplayState,
    effects: tuple[AnalyzeTrack, ...],
) -> None:
    start = DECK.put(replace(ASKED, analyzed=analyzed))
    found = Resolved(Resolve(LINK, lane=LANE), STREAM, "1234567890")
    assert resolved(start, found) == Outcome(DECK.put(after), effects=effects)
