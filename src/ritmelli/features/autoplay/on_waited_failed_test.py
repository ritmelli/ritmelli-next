from dataclasses import replace

import pytest

from ritmelli.features.autoplay.on_waited import waited
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.sources.effects import FindAlbumTrack, Hit, Similar

DECK = PlaybackState(Track("youtube:deck0000001", "Deck", 240.0), "playing")
FAILED = Entry("q1", "youtube:similar0001", "Failed", 180.0, similar=True, kind="song")
FLAT = Entry("q2", "youtube:similar0002", "Flat", 200.0, similar=True)
NEXT = Entry("q3", "youtube:similar0003", "Next", 220.0, similar=True)
KEPT = (
    VideoTempo("youtube:deck0000001", Tempo(98.0, 100.0)),
    VideoTempo(FLAT.ref, Tempo(None, None)),
)
HELD = (KEPT[0], VideoTempo(FAILED.ref, None), KEPT[1])
START = State().put(DECK).put(QueueState(items=(FAILED,)))
TEN_MINUTES = Waited(Wait(600.0, lane="autoplay.failed"), "2026-01-01T00:10:00+00:00")
CLIP = Similar(Hit("youtube:clip0000001", "Clip", 275.0, "Someone", None), "upload")
LATER = Similar(Hit("youtube:clip0000002", "Later", 200.0, "Channel", None), "video")
LOOKUP = Waited(Wait(600.0), "2026-01-01T00:10:00+00:00")
QUEUED = Entry("q4", CLIP.hit.ref, "Clip", 275.0, similar=True)


def test_ten_minutes_after_a_failure_the_video_waits_31_s_to_be_asked_again() -> None:
    start = START.put(AutoplayState(analyzed=HELD, settled=True))
    look = Wait(31.0, lane="autoplay.tempo")
    freed = START.put(AutoplayState(analyzed=KEPT, settled=True))
    assert waited(start, TEN_MINUTES) == Outcome(freed, effects=(look,))


@pytest.mark.parametrize(
    ("items", "analyzing"),
    [((FAILED,), NEXT.ref), ((), None)],
)
def test_no_wait_with_a_measure_in_flight_or_no_video_left_to_measure(
    items: tuple[Entry, ...], analyzing: str | None
) -> None:
    queue = START.put(QueueState(items=items))
    start = queue.put(AutoplayState(analyzed=HELD, analyzing=analyzing))
    freed = queue.put(AutoplayState(analyzed=KEPT, analyzing=analyzing))
    assert waited(start, TEN_MINUTES) == Outcome(freed)


def test_the_oldest_failed_lookup_with_its_clip_queued_is_asked_again() -> None:
    queue = State().put(QueueState(items=(QUEUED,)))
    start = queue.put(AutoplayState(failed_lookups=(CLIP, LATER)))
    left = queue.put(AutoplayState(failed_lookups=(LATER,)))
    again = FindAlbumTrack(CLIP.hit, "upload")
    assert waited(start, LOOKUP) == Outcome(left, effects=(again,))


@pytest.mark.parametrize("items", [(NEXT,), (replace(QUEUED, similar=False),)])
def test_a_failed_lookup_whose_clip_left_the_queue_asks_nothing(
    items: tuple[Entry, ...],
) -> None:
    queue = State().put(QueueState(items=items))
    start = queue.put(AutoplayState(failed_lookups=(CLIP,)))
    assert waited(start, LOOKUP) == Outcome(queue.put(AutoplayState()))
