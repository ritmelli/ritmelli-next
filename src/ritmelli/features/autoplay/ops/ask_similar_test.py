import pytest

from ritmelli.features.autoplay.ops.ask_similar import ask_similar
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import State
from ritmelli.sources.effects import FindSimilar

ADDED = "2026-01-01T00:00:00+00:00"
SHELF = LibraryState(
    shelf=(
        Record("r1", "One", 200.0, "abcdefghijk", None, None, ADDED),
        Record("r2", "Two", 200.0, None, None, None, ADDED),
    )
)


def test_the_video_of_the_record_on_the_deck_asks_on_the_lane_of_autoplay() -> None:
    deck = PlaybackState(Track("shelf:r1", "One"), "playing")
    asked = FindSimilar("youtube:abcdefghijk", 50, 60.0, 600.0, lane="autoplay.similar")
    assert ask_similar(State().put(SHELF).put(deck)) == (asked,)


@pytest.mark.parametrize(
    ("on", "deck"),
    [
        (False, PlaybackState(Track("youtube:abcdefghijk", "Video"), "playing")),
        (True, PlaybackState(Track("shelf:r2", "Two"), "playing")),
        (True, PlaybackState(Track("youtube:https://a.example/b", "A"), "playing")),
        (True, PlaybackState()),
    ],
)
def test_no_ask_when_autoplay_is_off_or_the_deck_has_no_youtube_video(
    on: bool, deck: PlaybackState
) -> None:
    start = State().put(SHELF).put(AutoplayState(on=on)).put(deck)
    assert ask_similar(start) == ()
