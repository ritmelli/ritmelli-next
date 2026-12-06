from dataclasses import replace

import pytest

from ritmelli.features.autoplay.on_waited import waited
from ritmelli.features.autoplay.on_waited_failed_test import CLIP, LOOKUP
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.state import (
    AnalysisAsked,
    DeckSettled,
    LibraryState,
    Record,
)
from ritmelli.features.playback.state import PlaybackState, Track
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


@pytest.mark.parametrize(
    ("autoplay", "asked"),
    [
        (AutoplayState(found=(CLIP,)), (FindAlbumTrack(CLIP.hit, "upload"),)),
        (AutoplayState(False, found=(CLIP,)), ()),
        (AutoplayState(found=(*SONGS, CLIP)), ()),
    ],
)
def test_a_failed_lookup_of_a_clip_in_the_next_hour_of_the_list_is_asked_again(
    autoplay: AutoplayState, asked: tuple[FindAlbumTrack, ...]
) -> None:
    start = State().put(replace(autoplay, failed_lookups=(CLIP,)))
    assert waited(start, LOOKUP) == Outcome(State().put(autoplay), effects=asked)
