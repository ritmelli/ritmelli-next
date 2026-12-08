from dataclasses import replace

import pytest

from ritmelli.features.autoplay.on_waited import waited
from ritmelli.features.autoplay.on_waited_failed_test import CLIP, LOOKUP, QUEUED
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.state import (
    AnalysisAsked,
    DeckSettled,
    LibraryState,
    Record,
)
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.sources.effects import FindAlbumTrack, Hit, Similar

RECORD = Record("r2", "Two", 180.0, None, None, None, "2000-01-01T00:00:00")
DECK = PlaybackState(Track("shelf:r2", "Two", 180.0), "playing")
TICK = Waited(Wait(31.0, lane="autoplay.settle"), "2026-01-01T00:00:00+00:00")
SONGS = tuple(
    Similar(Hit(f"youtube:song000000{n}", f"Song {n}", 720.0, None, None), "song")
    for n in range(5)
)


def test_at_31_s_the_record_on_the_deck_is_asked_and_the_library_told() -> None:
    start = State().put(DECK).put(LibraryState(shelf=(RECORD,)))
    after = start.put(AutoplayState(settled=True))
    again = Wait(1.0, lane="autoplay.tempo")
    events = (AnalysisAsked(RECORD), DeckSettled())
    assert waited(start, TICK) == Outcome(after, effects=(again,), events=events)


FULL = tuple(f"youtube:busy000000{n}" for n in range(5))


@pytest.mark.parametrize(
    ("items", "autoplay", "asked"),
    [
        (
            (),
            AutoplayState(found=(CLIP,), looking_up=FULL[:1]),
            (FindAlbumTrack(CLIP.hit, "upload"),),
        ),
        ((), AutoplayState(False, found=(CLIP,)), ()),
        ((), AutoplayState(found=(*SONGS, CLIP)), ()),
        ((), AutoplayState(found=(CLIP,), looking_up=FULL), ()),
        (
            (QUEUED,),
            AutoplayState(found=(*SONGS, CLIP)),
            (FindAlbumTrack(CLIP.hit, "upload"),),
        ),
    ],
)
def test_a_failed_lookup_of_a_clip_queued_or_in_the_next_hour_is_asked_again(
    items: tuple[Entry, ...], autoplay: AutoplayState, asked: tuple[FindAlbumTrack, ...]
) -> None:
    queue = State().put(QueueState(items=items))
    start = queue.put(replace(autoplay, failed_lookups=(CLIP,)))
    looking = (*autoplay.looking_up, *(each.hit.ref for each in asked))
    after = queue.put(replace(autoplay, looking_up=looking))
    assert waited(start, LOOKUP) == Outcome(after, effects=asked)
