from dataclasses import replace

from ritmelli.features.library.on_download_asked import download_asked
from ritmelli.features.library.state import Download, DownloadAsked, LibraryState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import DownloadAudio

TWO = "youtube:bbbbbbbbbbb"


def test_a_failed_download_goes_again_beside_the_others_and_then_waits() -> None:
    again = Download(TWO, "download", "Two", "running", 0.0, None, None, True, 0.0)
    three = replace(again, id="youtube:ccccccccccc", play=False)
    start = State().put(LibraryState(downloads=(replace(again, status="error"), three)))
    after = State().put(LibraryState(downloads=(three, again)))
    asked, sent = DownloadAsked(TWO, "Two", True), (DownloadAudio(TWO, TWO),)
    assert download_asked(start, asked) == Outcome(after, effects=sent)
    assert download_asked(after, asked) == Outcome(after)
