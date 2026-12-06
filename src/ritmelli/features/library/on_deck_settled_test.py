from dataclasses import replace

import pytest

from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.on_deck_settled import deck_settled
from ritmelli.features.library.state import DeckSettled, LibraryState, Record
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import FindAudio

VIDEO = "bbbbbbbbbbb"
ONE = Record("r1", "One", 200.0, "ccccccccccc", None, None, "2000-01-01T00:00:00")
TWO = Record(VIDEO, "Two", 180.0, VIDEO, None, None, "2000-01-01T00:00:00")
AGAIN = LibraryState(shelf=(ONE, TWO), listen_ref=f"shelf:{VIDEO}", listen_left=30.0)
ON_DECK = State().put(PlaybackState(Track(f"shelf:{VIDEO}", "Two"), "playing"))


@pytest.mark.parametrize("counted", [f"shelf:{VIDEO}", f"youtube:{VIDEO}"])
def test_the_settled_record_is_asked_though_its_listen_started_over(
    counted: str,
) -> None:
    start = ON_DECK.put(AGAIN).put(AutoplayState(settled=True, counted=counted))
    held = start.put(replace(AGAIN, analyzing=VIDEO))
    find = FindAudio(VIDEO, lane="library.analyze")
    assert deck_settled(start, DeckSettled()) == Outcome(held, effects=(find,))


@pytest.mark.parametrize(
    ("settled", "counted"),
    [(False, f"shelf:{VIDEO}"), (True, "youtube:ccccccccccc")],
)
def test_a_track_not_settled_or_not_the_counted_one_waits_for_its_listen(
    settled: bool, counted: str
) -> None:
    start = ON_DECK.put(AGAIN).put(AutoplayState(settled=settled, counted=counted))
    assert deck_settled(start, DeckSettled()) == Outcome(start)
