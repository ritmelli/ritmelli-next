import pytest

from ritmelli.features.autoplay.on_album_track_found import swap_for_album_track
from ritmelli.features.autoplay.on_album_track_found_test import (
    ALBUM,
    CLIP,
    COVER,
    OTHER,
    VIDEO,
    found,
)
from ritmelli.features.autoplay.on_similar_found import similar_found
from ritmelli.features.autoplay.on_similar_found_test import ASKED, entry, similar
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import NextChanged
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import SimilarFound

ALBUM_TRACK = Entry("q3", ALBUM, "Song", 238.0, "Artist", COVER, similar=True)


def test_a_similar_entry_that_fills_an_empty_queue_is_the_new_first() -> None:
    start = State().put(QueueState(next_qid=5))
    event = SimilarFound(ASKED, (similar("fits0000001"),))
    filled = QueueState(items=(entry("q5", "fits0000001"),), next_qid=6)
    assert similar_found(start, event) == Outcome(
        start.put(filled), events=(NextChanged(),)
    )


@pytest.mark.parametrize(
    ("items", "swapped", "events"),
    [
        ((VIDEO, OTHER), (ALBUM_TRACK, OTHER), (NextChanged(swapped=True),)),
        ((OTHER, VIDEO), (OTHER, ALBUM_TRACK), ()),
    ],
)
def test_only_the_album_track_swapped_in_first_tells_the_transition(
    items: tuple[Entry, ...],
    swapped: tuple[Entry, ...],
    events: tuple[NextChanged, ...],
) -> None:
    start = State().put(QueueState(items=items))
    after = start.put(QueueState(items=swapped)).put(AutoplayState(refused=(CLIP,)))
    assert swap_for_album_track(start, found(COVER)) == Outcome(after, events=events)
