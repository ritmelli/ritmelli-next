from ritmelli.features.autoplay.ops.measured import measured
from ritmelli.features.autoplay.ops.measured_and_ordered import measured_and_ordered
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import SimilarOrderedAfterEnd
from ritmelli.features.transition.state import NextChanged
from ritmelli.kernel import State
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import Hit, Similar
from ritmelli.storage.effects import SaveTempos

LINK = "youtube:https://soundcloud.com/artist/track"
SITE = "youtube:1234567890"
TEMPO = Tempo(124.0, 126.0)
EARLIER = VideoTempo("youtube:https://a.example/earlier", Tempo(90.0, 90.0))
START = State().put(AutoplayState(analyzed=(EARLIER,), analyzing=LINK))


def test_a_tempo_goes_to_disk_by_the_site_id_and_stays_on_the_link_in_memory() -> None:
    done = measured_and_ordered(START, SITE, TEMPO)
    kept = (EARLIER, VideoTempo(SITE, TEMPO), VideoTempo(LINK, TEMPO))
    saved = SaveTempos((VideoTempo(SITE, TEMPO),))
    after = AutoplayState(analyzed=kept)
    assert (done.state[AutoplayState], done.effects) == (after, (saved,))


def test_a_failure_of_a_link_stays_under_the_link_alone() -> None:
    done = measured(START, SITE)
    again = Wait(600.0, lane=f"autoplay.failed:{LINK}")
    after = AutoplayState(analyzed=(EARLIER, VideoTempo(LINK, None)))
    assert (done.state[AutoplayState], done.effects) == (after, (again,))


def test_a_measure_that_fills_the_queue_of_an_ended_deck_tells_the_queue() -> None:
    hit = Hit("youtube:fits0000001", "Fits", 200.0, "Channel", None)
    deck = PlaybackState(Track("youtube:seed0000000", "Seed"), "ended")
    start = State().put(deck).put(AutoplayState(found=(Similar(hit, "song"),)))
    done = measured_and_ordered(start, "youtube:seed0000000", TEMPO)
    assert done.events == (NextChanged(), SimilarOrderedAfterEnd())
