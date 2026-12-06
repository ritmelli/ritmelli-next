from dataclasses import replace

import pytest

from ritmelli.features.autoplay.on_waited import waited
from ritmelli.features.autoplay.on_waited_failed_test import CLIP, LOOKUP
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import FindAlbumTrack, Hit, Similar

SONGS = tuple(
    Similar(Hit(f"youtube:song000000{n}", f"Song {n}", 720.0, None, None), "song")
    for n in range(5)
)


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
