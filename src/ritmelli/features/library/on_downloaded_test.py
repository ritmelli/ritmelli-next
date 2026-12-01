from dataclasses import replace

import pytest

from ritmelli.features.library.on_downloaded import downloaded
from ritmelli.features.library.state import Download, LibraryState, Record
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.features.queue.state import DeckAsked
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import DownloadAudio, Downloaded, Hit
from ritmelli.storage.effects import AudioFile, SaveShelf

ID = "bbbbbbbbbbb"
ADDED = "2000-01-01T00:00:00"
VIDEO = f"youtube:{ID}"
AT = Anchor(0, 30.0)
OTHERS = (
    PlaybackState(Track("mock:one", "One"), "loading", anchor=AT),
    PlaybackState(Track("mock:two", "Two"), "playing", anchor=AT),
)


def test_the_record_and_its_file_go_on_the_shelf_and_the_deck_loading_it_asks() -> None:
    running = Download(VIDEO, "download", "x", "running", 0.5, None, None, True, 0.0)
    other = replace(running, id="mock:one")
    deck = PlaybackState(Track(VIDEO, "x"), "loading", None, True, AT)
    start = State().put(LibraryState(downloads=(running, other))).put(deck)
    hit = Hit(VIDEO, "Two", 180.0, "Channel", "thumb")
    event = Downloaded(DownloadAudio(VIDEO, VIDEO), f"{ID}.webm", hit, ADDED)
    record = Record(ID, "Two", 180.0, ID, "thumb", "Channel", ADDED)
    done = replace(running, status="done", progress=1.0, record_id=ID, label="Two")
    track = Track(f"shelf:{ID}", "Two", 180.0, "Channel", "thumb")
    assert downloaded(start, event) == Outcome(
        start.put(LibraryState(shelf=(record,), downloads=(done, other))),
        effects=(SaveShelf((record,), (AudioFile(ID, f"{ID}.webm"),)),),
        events=(DeckAsked(track, 30.0, True),),
    )


@pytest.mark.parametrize("deck", OTHERS)
def test_the_old_copy_goes_and_another_deck_stays(deck: PlaybackState) -> None:
    hit = Hit("mock:two", "Two", 180.0, "Mock", None)
    event = Downloaded(DownloadAudio("mock:two", "mock:two"), "two.mock", hit, ADDED)
    record = Record("two", "Two", 180.0, None, None, "Mock", ADDED)
    kept = replace(record, id="one")
    start = State().put(LibraryState(shelf=(kept, replace(record, title="Old"))))
    assert downloaded(start.put(deck), event) == Outcome(
        start.put(LibraryState(shelf=(kept, record))).put(deck),
        effects=(SaveShelf((kept, record), (AudioFile("two", "two.mock"),)),),
    )
