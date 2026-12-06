import pytest

from ritmelli.features.autoplay.ops.measured import measured
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait

LINK = "youtube:https://soundcloud.com/artist/track"
SITE = "youtube:1234567890"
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
    start = State().put(AutoplayState(analyzing=LINK))
    after = AutoplayState(analyzed=kept)
    assert measured(start, SITE, tempo) == Outcome(start.put(after), effects=again)
