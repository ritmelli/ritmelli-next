from dataclasses import asdict, replace
from pathlib import Path

from ritmelli.features.library.state import LibraryState
from ritmelli.kernel import Emit, State, runs
from ritmelli.storage import disk
from ritmelli.storage.album_tracks.run import VERSION, read_new, read_old
from ritmelli.storage.effects import SaveLoudness
from ritmelli.storage.legacy import loudness as legacy
from ritmelli.storage.legacy.folder import LIBRARY

NAME = "loudness.json"
WHAT = "loudness measures"

memory: list[tuple[Path, str | None]] = []


def opened(folder: Path, state: State, /) -> tuple[State, tuple[str, ...]]:
    here = folder / LIBRARY
    notes: list[str] = []
    old = legacy.measured(read_old(here / legacy.NAME, WHAT, notes))
    new, blocked = read_new(here / NAME, LibraryState, "loudness", WHAT, notes)
    found = {each.ref: each for each in (*old, *new.loudness)}
    memory[:] = [(here / NAME, blocked)]
    library = replace(state[LibraryState], loudness=tuple(found.values()))
    return state.put(library), tuple(notes)


@runs(SaveLoudness, rail="storage")
def save_loudness(effect: SaveLoudness, _emit: Emit, /) -> None:
    [(path, blocked)] = memory
    if blocked:
        raise RuntimeError(blocked)
    disk.write(
        path,
        {"version": VERSION, "loudness": [asdict(each) for each in effect.loudness]},
    )
