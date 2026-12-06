import pytest

from ritmelli.features.autoplay.on_waited import waited
from ritmelli.features.autoplay.state import AutoplayState, VideoAlbumTrack
from ritmelli.features.library.state import DeckSettled, LibraryState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.sources.effects import Hit, Resolve, Similar

VIDEO = "youtube:deck0000001"
DECK = PlaybackState(Track(VIDEO, "Deck", 240.0), "paused")
SIMILAR = Entry("q1", "youtube:similar0001", "Similar", 180.0, similar=True)
START = State().put(DECK).put(QueueState(items=(SIMILAR,))).put(AutoplayState())
TICK = Waited(Wait(31.0, lane="autoplay.settle"), "2026-01-01T00:00:00+00:00")
RETRY = Waited(Wait(1.0, lane="autoplay.tempo"), "2026-01-01T00:00:00+00:00")
LOOKUP = Waited(Wait(600.0), "2026-01-01T00:10:00+00:00")
TOLD = (DeckSettled(),)


def test_the_wait_asks_for_the_stream_of_the_first_video_with_the_deck_paused() -> None:
    measuring = AutoplayState(analyzing=VIDEO, analyzing_duration=240.0, settled=True)
    asked = START.put(measuring)
    resolve = Resolve(VIDEO, lane="autoplay.tempo")
    assert waited(START, TICK) == Outcome(asked, effects=(resolve,), events=TOLD)


def test_with_autoplay_off_the_wait_settles_the_track_and_tells_the_library() -> None:
    off = START.put(AutoplayState(on=False))
    after = off.put(AutoplayState(on=False, settled=True))
    assert waited(off, TICK) == Outcome(after, events=TOLD)


def test_while_the_library_measures_it_looks_again() -> None:
    start = START.put(LibraryState(analyzing="r1"))
    again = Wait(1.0, lane="autoplay.tempo")
    after = start.put(AutoplayState(settled=True))
    assert waited(start, TICK) == Outcome(after, effects=(again,), events=TOLD)


@pytest.mark.parametrize(("tick", "analyzing"), [(TICK, SIMILAR.ref), (RETRY, None)])
def test_a_measure_in_flight_at_31_s_or_a_retry_before_them_asks_nothing(
    tick: Waited, analyzing: str | None
) -> None:
    start = START.put(AutoplayState(analyzing=analyzing))
    settled = AutoplayState(analyzing=analyzing, settled=tick is TICK)
    told = TOLD if tick is TICK else ()
    assert waited(start, tick) == Outcome(start.put(settled), events=told)


def test_a_failed_lookup_of_a_clip_its_other_lookup_answered_asks_nothing() -> None:
    clip = Similar(Hit(SIMILAR.ref, "Similar", 180.0, "Channel", None), "video")
    answer = (VideoAlbumTrack(SIMILAR.ref, None),)
    start = START.put(AutoplayState(looked_up=answer, failed_lookups=(clip,)))
    assert waited(start, LOOKUP) == Outcome(START.put(AutoplayState(looked_up=answer)))
