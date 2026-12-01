from dataclasses import replace

from ritmelli.features.library.state import Download, LibraryState
from ritmelli.features.queue.ops.shelved import shelved
from ritmelli.kernel import State
from ritmelli.sources.effects import DownloadAudio


def download(
    state: State, ref: str, label: str, play: bool, /
) -> tuple[State, tuple[DownloadAudio, ...]]:
    library = state[LibraryState]
    running = [each.id for each in library.downloads if each.status == "running"]
    if ref in running or shelved(state, ref.removeprefix("youtube:")):
        return state, ()
    asked = Download(ref, "download", label, "running", 0.0, None, None, play, 0.0)
    others = tuple(each for each in library.downloads if each.id != ref)
    library = replace(library, downloads=(*others, asked))
    return state.put(library), (DownloadAudio(ref, ref),)
