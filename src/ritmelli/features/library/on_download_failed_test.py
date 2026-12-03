from dataclasses import replace

from ritmelli.features.library.on_download_failed import download_failed
from ritmelli.features.library.state import Download, LibraryState
from ritmelli.features.queue.state import DownloadLost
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


def test_the_download_turns_to_an_error_and_the_queue_hears_of_it() -> None:
    assert download_failed(START, FAILED) == Outcome(
        AFTER, events=(DownloadLost(TWO, "gone"),)
    )
