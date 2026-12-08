import pytest

from ritmelli.features.autoplay.on_similar_asked import similar_asked
from ritmelli.features.autoplay.on_similar_asked_test import QUEUED
from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState, SimilarOrderedAfterEnd
from ritmelli.kernel import Effect, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import FindAlbumTrack, FindSimilar, Hit, Similar

NEXT = Similar(Hit("youtube:next0000001", "Next", 200.0, "Next", None), "video")
TAIL = tuple(
    Entry(f"q{n}", f"youtube:queued00{n:03d}", "Queued", 200.0, similar=True)
    for n in range(4)
)
DECK = "youtube:similar0001"
RADIO = FindSimilar(DECK, 50, 60.0, 600.0, lane="autoplay.similar")
WAIT = Wait(31.0, lane="autoplay.settle")
LOOKUP = FindAlbumTrack(NEXT.hit, "video")


@pytest.mark.parametrize(
    ("tail", "effects"), [(4, (WAIT, LOOKUP)), (3, (RADIO, WAIT, LOOKUP))]
)
def test_a_similar_track_that_starts_fills_from_the_list_then_asks_with_room_left(
    tail: int, effects: tuple[Effect, ...]
) -> None:
    deck = PlaybackState(Track(DECK, "Similar", 200.0), "playing")
    queue = QueueState(items=TAIL[:tail], next_qid=4)
    listed = AutoplayState(found=(NEXT,), last_similar=DECK)
    start = State().put(deck).put(queue).put(listed)
    done = similar_asked(start, SimilarAsked(new_track=True, track=DECK))
    refs = tuple(each.ref for each in done.state[QueueState].items)
    queued = tuple(each.ref for each in TAIL[:tail])
    assert (refs, done.effects) == ((*queued, NEXT.hit.ref), effects)


def test_a_fill_after_the_deck_ended_tells_the_queue() -> None:
    deck = PlaybackState(Track(DECK, "Similar", 200.0), "ended")
    queue = QueueState(items=TAIL, next_qid=4)
    start = State().put(deck).put(queue).put(AutoplayState(found=(NEXT,)))
    done = similar_asked(start, SimilarAsked())
    refs = tuple(each.ref for each in done.state[QueueState].items)
    queued = tuple(each.ref for each in TAIL)
    told = (SimilarOrderedAfterEnd(),)
    assert (refs, done.events) == ((*queued, NEXT.hit.ref), told)


def test_an_ask_for_similar_tracks_brings_a_clip_of_the_list_and_its_lookup() -> None:
    clip = Similar(Hit("youtube:clip0000001", "Clip", 200.0, None, None), "video")
    done = similar_asked(QUEUED.put(AutoplayState(found=(clip,))), SimilarAsked())
    assert done.effects[-1:] == (FindAlbumTrack(clip.hit, "video"),)
