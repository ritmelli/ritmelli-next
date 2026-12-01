from dataclasses import replace

import pytest

from ritmelli.audio.effects import StopDeck
from ritmelli.features.library.on_download_failed import download_failed
from ritmelli.features.library.state import Download, LibraryState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State, message
from ritmelli.sources.effects import DownloadAudio, DownloadFailed

TWO = "youtube:bbbbbbbbbbb"
RUNNING = Download(TWO, "download", "Two", "running", 0.5, None, None, True, 0.0)
FAILED = DownloadFailed(DownloadAudio(TWO, TWO), "gone")
SAID = message(download_failed.__module__, "download.failed", detail="gone")
THREE = replace(RUNNING, id="youtube:ccccccccccc")
START = State().put(LibraryState(downloads=(RUNNING, THREE)))
ERROR = replace(RUNNING, status="error", error=SAID)
AFTER = State().put(LibraryState(downloads=(ERROR, THREE)))
OTHERS = (
    PlaybackState(Track("youtube:ccccccccccc", "Three"), "loading"),
    PlaybackState(Track(TWO, "Two"), "playing"),
)


def test_the_deck_loading_the_video_stops_and_says_why() -> None:
    start = START.put(PlaybackState(Track(TWO, "Two"), "loading"))
    queue, why = "ritmelli.features.queue", {"title": "Two", "detail": "gone"}
    error = message(queue, "queue.play_failed", **why)
    assert download_failed(start, FAILED) == Outcome(
        AFTER.put(PlaybackState(error=error)), effects=(StopDeck(lane="deck.load"),)
    )


@pytest.mark.parametrize("deck", OTHERS)
def test_a_deck_off_the_loading_of_the_video_stays(deck: PlaybackState) -> None:
    assert download_failed(START.put(deck), FAILED) == Outcome(AFTER.put(deck))
