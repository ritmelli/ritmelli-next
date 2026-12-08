import pytest

from ritmelli.features.autoplay.ops.ask_similar import ask_similar
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import FindSimilar, Hit, Similar

ADDED = "2026-01-01T00:00:00+00:00"
SHELF = LibraryState(
    shelf=(Record("r1", "One", 200.0, "abcdefghijk", None, None, ADDED),)
)
LEFT = Similar(Hit("youtube:left0000001", "Left", 200.0, "Left", None), "song")


def test_the_video_of_the_record_on_the_deck_asks_on_the_lane_of_autoplay() -> None:
    deck = PlaybackState(Track("shelf:r1", "One"), "playing")
    asked = FindSimilar("youtube:abcdefghijk", 50, 60.0, 600.0, lane="autoplay.similar")
    assert ask_similar(State().put(SHELF).put(deck)).effects == (asked,)


@pytest.mark.parametrize(
    ("on", "deck"),
    [
        (False, PlaybackState(Track("youtube:abcdefghijk", "Video"), "playing")),
        (True, PlaybackState(Track("youtube:https://a.example/b", "A"), "playing")),
    ],
)
def test_no_ask_when_autoplay_is_off_or_the_deck_has_no_youtube_video(
    on: bool, deck: PlaybackState
) -> None:
    start = State().put(SHELF).put(AutoplayState(on=on)).put(deck)
    assert ask_similar(start).effects == ()


@pytest.mark.parametrize(
    ("similar", "played", "asks"),
    [(4, (LEFT.hit.ref,), True), (5, (LEFT.hit.ref,), False), (4, (), False)],
)
def test_the_room_asks_only_once_the_list_has_no_track_left_to_add(
    similar: int, played: tuple[str, ...], asks: bool
) -> None:
    tail = tuple(
        Entry(f"q{n}", f"youtube:queued00{n:03d}", "Queued", similar=True)
        for n in range(similar)
    )
    queue = QueueState(items=(Entry("q9", "mock:mine", "Mine"), *tail), played=played)
    deck = PlaybackState(Track("youtube:abcdefghijk", "Video"), "playing")
    listed = AutoplayState(found=(LEFT,), last_similar="youtube:abcdefghijk")
    start = State().put(deck).put(queue).put(listed)
    asked = FindSimilar("youtube:abcdefghijk", 50, 60.0, 600.0, lane="autoplay.similar")
    assert ask_similar(start).effects == ((asked,) if asks else ())
