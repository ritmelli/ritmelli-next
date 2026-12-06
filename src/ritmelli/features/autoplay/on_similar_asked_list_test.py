import pytest

from ritmelli.features.autoplay.on_similar_asked import similar_asked
from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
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
    ("played", "added", "effects"),
    [((), (NEXT.hit.ref,), (WAIT, LOOKUP)), ((NEXT.hit.ref,), (), (RADIO, WAIT))],
)
def test_a_similar_track_that_starts_takes_the_list_and_asks_once_it_has_none_left(
    played: tuple[str, ...], added: tuple[str, ...], effects: tuple[Effect, ...]
) -> None:
    deck = PlaybackState(Track(DECK, "Similar", 200.0), "playing")
    queue = QueueState(items=TAIL, played=played, next_qid=4)
    start = State().put(deck).put(queue).put(AutoplayState(found=(NEXT,)))
    done = similar_asked(start, SimilarAsked(new_track=True, track=DECK))
    refs = tuple(each.ref for each in done.state[QueueState].items)
    assert (refs, done.effects) == ((*(e.ref for e in TAIL), *added), effects)
