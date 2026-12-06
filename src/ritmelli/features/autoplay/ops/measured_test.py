import pytest

from ritmelli.features.autoplay.ops.measured import measured
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import Resolve

LINK = "youtube:https://soundcloud.com/artist/track"
SITE = "youtube:1234567890"
NEXT = Entry("q1", "youtube:similar0001", "Next", 180.0, similar=True, kind="song")
TEMPO = Tempo(124.0, 126.0)


@pytest.mark.parametrize(
    ("tempo", "kept", "again"),
    [
        (TEMPO, (VideoTempo(LINK, TEMPO), VideoTempo(SITE, TEMPO)), ()),
        (
            None,
            (VideoTempo(LINK, None),),
            (Wait(600.0, lane=f"autoplay.failed:{LINK}"),),
        ),
    ],
)
def test_a_link_keeps_its_tempo_under_the_id_of_its_site_too_and_a_failure_alone(
    tempo: Tempo | None, kept: tuple[VideoTempo, ...], again: tuple[Wait, ...]
) -> None:
    deck = PlaybackState(Track(LINK, "Link", 240.0), "playing")
    measuring = AutoplayState(analyzing=LINK, analyzing_duration=240.0, settled=True)
    start = State().put(deck).put(QueueState(items=(NEXT,))).put(measuring)
    after = AutoplayState(
        analyzed=kept,
        analyzing=NEXT.ref,
        analyzing_duration=NEXT.duration,
        settled=True,
    )
    asked = (Resolve(NEXT.ref, lane="autoplay.tempo"), *again)
    assert measured(start, SITE, tempo) == Outcome(start.put(after), effects=asked)
