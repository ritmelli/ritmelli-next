from dataclasses import replace

from ritmelli.features.library.state import LibraryState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import DownloadProgressed


@on(DownloadProgressed)
def download_progressed(state: State, event: DownloadProgressed, /) -> Outcome[Result]:
    library = state[LibraryState]
    downloads = tuple(
        replace(each, progress=event.progress) if each.id == event.job else each
        for each in library.downloads
    )
    return Outcome(state.put(replace(library, downloads=downloads)))
