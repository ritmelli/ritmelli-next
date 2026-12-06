from dataclasses import replace

from ritmelli.audio.effects import LoadDeck, LoudnessMeasured
from ritmelli.features.library.on_loudness_measured import loudness_measured
from ritmelli.features.library.state import LibraryState, Record, VideoLoudness
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import SaveLoudness, SaveShelf

ONE = Record("r1", "One", 200.0, None, None, None, "2000-01-01T00:00:00")
TWO = Record("r2", "Two", 180.0, "dQw4w9WgXcQ", None, None, "2000-01-01T00:00:00")
MEASURED = LoudnessMeasured(LoadDeck("https://example.com/a", 0.0, False, None), -14.26)
OFF_THE_SHELF = PlaybackState(Track("youtube:aaaaaaaaaaa", "Other"), "playing")
KEPT = (
    VideoLoudness("youtube:aaaaaaaaaaa", -20.0),
    VideoLoudness("youtube:bbbbbbbbbbb", -8.0),
)


def _start(deck: PlaybackState) -> State:
    return State().put(LibraryState(shelf=(ONE, TWO), loudness=KEPT)).put(deck)


def test_the_record_on_the_deck_keeps_the_measure_and_the_shelf_is_saved() -> None:
    start = _start(PlaybackState(Track("youtube:dQw4w9WgXcQ", "Two"), "playing"))
    shelf = (ONE, replace(TWO, lufs=-14.26))
    kept = start.put(LibraryState(shelf=shelf, loudness=KEPT))
    assert loudness_measured(start, MEASURED) == Outcome(
        kept, effects=(SaveShelf(shelf),)
    )


def test_a_video_off_the_shelf_keeps_its_rounded_measure_in_place_of_the_old() -> None:
    start = _start(OFF_THE_SHELF)
    loudness = (KEPT[1], VideoLoudness("youtube:aaaaaaaaaaa", -14.3))
    kept = start.put(LibraryState(shelf=(ONE, TWO), loudness=loudness))
    assert loudness_measured(start, MEASURED) == Outcome(
        kept, effects=(SaveLoudness(loudness),)
    )


def test_an_empty_deck_keeps_no_measure() -> None:
    start = _start(PlaybackState())
    assert loudness_measured(start, MEASURED) == Outcome(start)


def test_a_measure_after_its_record_was_deleted_goes_to_its_video() -> None:
    start = _start(PlaybackState(Track("shelf:aaaaaaaaaaa", "Other"), "playing"))
    loudness = (KEPT[1], VideoLoudness("youtube:aaaaaaaaaaa", -14.3))
    kept = start.put(LibraryState(shelf=(ONE, TWO), loudness=loudness))
    assert loudness_measured(start, MEASURED) == Outcome(
        kept, effects=(SaveLoudness(loudness),)
    )


def test_a_measure_after_a_deleted_record_of_another_site_goes_to_its_id() -> None:
    start = _start(PlaybackState(Track("shelf:1234567890", "Three"), "playing"))
    loudness = (*KEPT, VideoLoudness("youtube:1234567890", -14.3))
    kept = start.put(LibraryState(shelf=(ONE, TWO), loudness=loudness))
    assert loudness_measured(start, MEASURED) == Outcome(
        kept, effects=(SaveLoudness(loudness),)
    )


def test_a_stream_of_another_source_keeps_its_measure_under_its_ref() -> None:
    start = _start(PlaybackState(Track("mock:three", "Three"), "playing"))
    loudness = (*KEPT, VideoLoudness("mock:three", -14.3))
    kept = start.put(LibraryState(shelf=(ONE, TWO), loudness=loudness))
    assert loudness_measured(start, MEASURED) == Outcome(
        kept, effects=(SaveLoudness(loudness),)
    )
