from dataclasses import replace
from typing import Literal

import pytest

from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.on_downloaded import downloaded
from ritmelli.features.library.state import Download, LibraryState, Record, Tempo
from ritmelli.features.playback.state import Anchor, PlaybackState, SwapAsked, Track
from ritmelli.features.queue.state import DeckAsked
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import DownloadAudio, Downloaded, Hit
from ritmelli.storage.effects import AudioFile, SaveShelf

ID = "1234567890"
ADDED = "2000-01-01T00:00:00"
VIDEO = f"youtube:{ID}"
LINK = "https://example.com/two"
AT = Anchor(0, 30.0)
OTHERS = (
    PlaybackState(Track("mock:one", "One"), "loading", anchor=AT),
    PlaybackState(Track("mock:one", "One"), "playing", anchor=AT),
)
HIT = Hit("mock:two", "Two", 180.0, "Mock", None)
TWO = Downloaded(DownloadAudio("mock:two", "mock:two"), "two.mock", HIT, ADDED)
RECORD = Record("two", "Two", 180.0, None, None, "Mock", ADDED)


@pytest.mark.parametrize(("similar", "seed"), [(False, None), (True, "One")])
def test_the_record_goes_on_the_shelf_and_the_deck_loading_its_link_keeps_it(
    similar: bool, seed: str | None
) -> None:
    fetched = f"youtube:{LINK}"
    running = Download(fetched, "download", "x", "running", 0.5, None, None, True, 0.0)
    other = replace(running, id="mock:one")
    tempo = Tempo(127.46, None)
    deck = PlaybackState(
        Track(fetched, "x", similar=similar, seed_title=seed), "loading", None, True, AT
    )
    start = State().put(LibraryState(downloads=(running, other))).put(deck)
    start = start.put(AutoplayState(analyzed=(VideoTempo(VIDEO, tempo),)))
    hit = Hit(VIDEO, "Two", 180.0, "Channel", "thumb")
    event = Downloaded(DownloadAudio(fetched, fetched), f"{ID}.webm", hit, ADDED)
    record = Record(ID, "Two", 180.0, ID, "thumb", "Channel", ADDED, tempo=tempo)
    done = replace(running, status="done", progress=1.0, record_id=ID, label="Two")
    track = Track(
        f"shelf:{ID}", "Two", 180.0, "Channel", "thumb", tempo, LINK, similar, seed
    )
    assert downloaded(start, event) == Outcome(
        start.put(LibraryState(shelf=(record,), downloads=(done, other))),
        effects=(SaveShelf((record,), (AudioFile(ID, f"{ID}.webm"),)),),
        events=(DeckAsked(track, 30.0, True),),
    )


@pytest.mark.parametrize("deck", OTHERS)
def test_the_old_copy_goes_and_another_deck_stays(deck: PlaybackState) -> None:
    kept = replace(RECORD, id="one")
    start = State().put(LibraryState(shelf=(kept, replace(RECORD, title="Old"))))
    assert downloaded(start.put(deck), TWO) == Outcome(
        start.put(LibraryState(shelf=(kept, RECORD))).put(deck),
        effects=(SaveShelf((kept, RECORD), (AudioFile("two", "two.mock"),)),),
    )


@pytest.mark.parametrize("status", ["playing", "paused"])
def test_the_deck_on_the_stream_asks_for_the_file_of_its_record(
    status: Literal["playing", "paused"],
) -> None:
    start = State().put(PlaybackState(Track("mock:two", "Two"), status))
    assert downloaded(start, TWO) == Outcome(
        start.put(LibraryState(shelf=(RECORD,))),
        effects=(SaveShelf((RECORD,), (AudioFile("two", "two.mock"),)),),
        events=(SwapAsked("two"),),
    )
