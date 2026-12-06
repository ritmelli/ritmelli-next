import pytest

from ritmelli.features.autoplay.on_waited import waited
from ritmelli.features.autoplay.state import AutoplayState, VideoAlbumTrack
from ritmelli.features.library.state import LibraryState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.sources.effects import Hit, Resolve, Similar

VIDEO = "youtube:deck0000001"
DECK = PlaybackState(Track(VIDEO, "Deck", 240.0), "playing")
SIMILAR = Entry("q1", "youtube:similar0001", "Similar", 180.0, similar=True)
START = State().put(DECK).put(QueueState(items=(SIMILAR,))).put(AutoplayState())
TICK = Waited(Wait(31.0, lane="autoplay.tempo"), "2026-01-01T00:00:00+00:00")
LOOKUP = Waited(Wait(600.0), "2026-01-01T00:10:00+00:00")


def test_the_wait_asks_for_the_stream_of_the_first_video_with_no_tempo() -> None:
    asked = START.put(AutoplayState(analyzing=VIDEO))
    resolve = Resolve(VIDEO, lane="autoplay.tempo")
    assert waited(START, TICK) == Outcome(asked, effects=(resolve,))


@pytest.mark.parametrize(
    "start",
    [
        START.put(AutoplayState(on=False)),
        START.put(PlaybackState(DECK.track, "paused")),
    ],
)
def test_nothing_is_asked_with_autoplay_off_or_the_deck_paused(start: State) -> None:
    assert waited(start, TICK) == Outcome(start)


def test_while_the_library_measures_it_looks_again() -> None:
    start = START.put(LibraryState(analyzing="r1"))
    again = Wait(1.0, lane="autoplay.tempo")
    assert waited(start, TICK) == Outcome(start, effects=(again,))


def test_a_failed_lookup_of_a_clip_its_other_lookup_answered_asks_nothing() -> None:
    clip = Similar(Hit(SIMILAR.ref, "Similar", 180.0, "Channel", None), "video")
    answer = (VideoAlbumTrack(SIMILAR.ref, None),)
    start = START.put(AutoplayState(looked_up=answer, failed_lookups=(clip,)))
    assert waited(start, LOOKUP) == Outcome(START.put(AutoplayState(looked_up=answer)))
