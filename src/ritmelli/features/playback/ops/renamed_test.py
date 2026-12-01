import pytest

from ritmelli.features.playback.ops.renamed import renamed
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import State


def test_the_deck_that_plays_the_ref_takes_the_title() -> None:
    playing = State().put(PlaybackState(Track("shelf:r1", "One"), "playing"))
    deck = PlaybackState(Track("shelf:r1", "Uno"), "playing")
    assert renamed(playing, "shelf:r1", "Uno") == State().put(deck)


@pytest.mark.parametrize("track", [Track("shelf:r2", "Two"), None])
def test_a_deck_with_another_track_or_none_stays_as_it_was(track: Track | None) -> None:
    start = State().put(PlaybackState(track))
    assert renamed(start, "shelf:r1", "Uno") == start
