from ritmelli.audio.effects import ReadPosition
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.ops.retire import retire
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State

ADDED = "2026-01-01T00:00:00+00:00"
R1 = Record("r1", "One", 180.0, "abcdefghijk", None, None, ADDED)
SHELF = State().put(LibraryState(shelf=(R1,)))
ONE = Track("shelf:r1", "One", 180.0)
VIDEO = "youtube:abcdefghijk"


def test_a_loading_record_counts_as_its_video_and_a_mock_or_a_link_does_not() -> None:
    loading = SHELF.put(PlaybackState(ONE, "loading", starting=True))
    assert retire(loading)[0][QueueState].played == (VIDEO,)
    mock = State().put(PlaybackState(Track("mock:one", "One"), "playing"))
    assert retire(mock)[0][QueueState].played == ()
    pasted = Track("youtube:https://example.com/song", "Song")
    link = State().put(PlaybackState(pasted, "playing"))
    assert retire(link)[0][QueueState].played == ()
    short = State().put(PlaybackState(Track("youtube:abcdefghij", "Ten"), "playing"))
    assert retire(short)[0][QueueState].played == ()


def test_the_same_video_twice_in_a_row_is_played_once() -> None:
    before = QueueState(played=("youtube:zyxwvutsrqp", VIDEO))
    start = SHELF.put(before).put(PlaybackState(ONE, "playing"))
    assert retire(start)[0][QueueState].played == before.played


def test_the_video_past_two_thousand_drops_the_oldest() -> None:
    old = tuple(f"youtube:{n:011d}" for n in range(2000))
    start = SHELF.put(QueueState(played=old)).put(PlaybackState(ONE, "playing"))
    assert retire(start)[0][QueueState].played == (*old[1:], VIDEO)


def test_a_record_that_plays_leaves_with_a_read_and_one_that_ended_does_not() -> None:
    playing = SHELF.put(PlaybackState(ONE, "playing"))
    assert retire(playing)[1] == (ReadPosition("save:shelf:r1"),)
    assert retire(SHELF.put(PlaybackState(ONE, "ended")))[1] == ()
