from ritmelli.features.library.on_downloaded import downloaded
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import DownloadAudio, Downloaded, Hit
from ritmelli.storage.effects import AudioFile, SaveShelf

ADDED = "2000-01-01T00:00:00"
HIT = Hit("mock:two", "Two", 180.0, "Mock", None)
TWO = Downloaded(DownloadAudio("mock:two", "mock:two"), "two.mock", HIT, ADDED)
RECORD = Record("two", "Two", 180.0, None, None, "Mock", ADDED)


def test_an_ended_deck_of_the_downloaded_track_does_not_reload() -> None:
    deck = PlaybackState(Track("mock:two", "Two"), "ended", anchor=Anchor(0, 30.0))
    start = State().put(deck)
    assert downloaded(start, TWO) == Outcome(
        start.put(LibraryState(shelf=(RECORD,))),
        effects=(SaveShelf((RECORD,), (AudioFile("two", "two.mock"),)),),
    )
