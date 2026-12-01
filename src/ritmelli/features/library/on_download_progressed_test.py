from dataclasses import replace

from ritmelli.features.library.on_download_progressed import download_progressed
from ritmelli.features.library.state import Download, LibraryState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import DownloadProgressed


def test_the_progress_goes_to_the_download_of_its_job_only() -> None:
    two = Download("mock:two", "download", "", "running", 0.0, None, None, False, 0.0)
    three = replace(two, id="mock:three")
    start = State().put(LibraryState(downloads=(two, three)))
    after = State().put(LibraryState(downloads=(replace(two, progress=0.5), three)))
    progressed = DownloadProgressed("mock:two", 0.5)
    assert download_progressed(start, progressed) == Outcome(after)
