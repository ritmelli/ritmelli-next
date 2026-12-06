from ritmelli.features.autoplay.ops.left_out import left_out
from ritmelli.features.library.delete import Delete
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.ops.retire import retire
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State
from ritmelli.testing import run

ADDED = "2000-01-01T00:00:00"
FILE = Record("r1", "File", 200.0, None, None, None, ADDED)
GONE = Record("r2", "Gone", 200.0, "gone0000001", None, None, ADDED)
VIDEO = "youtube:gone0000001"
NEXT = Track("youtube:next0000001", "Next")
OLD = tuple(f"youtube:{n:011d}" for n in range(2000))


def _deck(ref: str, played: tuple[str, ...] = (), /) -> State:
    shelf = State().put(LibraryState(shelf=(FILE, GONE)))
    deck = PlaybackState(Track(ref, "Deck"), "playing")
    return shelf.put(deck).put(QueueState(played=played))


def test_the_video_of_a_record_deleted_on_the_deck_stays_out_of_the_radio() -> None:
    retired, _ = retire(run(_deck("shelf:r2"), Delete("r2")).state)
    on_next = retired.put(PlaybackState(NEXT, "playing"))
    assert left_out(on_next) == {VIDEO, NEXT.ref}


def test_only_a_record_with_a_video_on_the_deck_joins_the_videos_played() -> None:
    off_deck = run(_deck("shelf:r1", OLD), Delete("r2")).state
    no_video = run(_deck("shelf:r1", OLD), Delete("r1")).state
    on_deck = run(_deck("shelf:r2", OLD), Delete("r2")).state
    again = run(_deck("shelf:r2", (VIDEO,)), Delete("r2")).state
    assert off_deck[QueueState].played == no_video[QueueState].played == OLD
    assert on_deck[QueueState].played == (*OLD[1:], VIDEO)
    assert again[QueueState].played == (VIDEO,)
