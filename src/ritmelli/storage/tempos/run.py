from dataclasses import asdict, replace
from pathlib import Path

from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.state import LibraryState
from ritmelli.kernel import Emit, State, runs
from ritmelli.storage import disk
from ritmelli.storage.album_tracks.run import VERSION, read_new, read_old
from ritmelli.storage.effects import SaveTempos
from ritmelli.storage.legacy import tempos as legacy
from ritmelli.storage.legacy.folder import LIBRARY

NAME = "tempos.json"

memory: list[tuple[Path, str | None]] = []


def opened(folder: Path, state: State, /) -> tuple[State, tuple[str, ...]]:
    here = folder / LIBRARY
    notes: list[str] = []
    old = legacy.analyzed(read_old(here / legacy.NAME, "tempos", notes))
    new, blocked = read_new(here / NAME, "analyzed", "tempos", notes)
    found = {each.ref: each for each in (*old, *new.analyzed)}
    memory[:] = [(here / NAME, blocked)]
    autoplay = replace(state[AutoplayState], analyzed=tuple(found.values()))
    tempo_of = {ref.removeprefix("youtube:"): each.tempo for ref, each in found.items()}
    library = state[LibraryState]
    shelf = tuple(
        replace(each, tempo=tempo_of[each.youtube_id])
        if each.tempo is None and each.lufs is not None and each.youtube_id in tempo_of
        else each
        for each in library.shelf
    )
    measured = replace(library, shelf=shelf)
    return state.put(autoplay).put(measured), tuple(notes)


@runs(SaveTempos, rail="storage")
def save_tempos(effect: SaveTempos, _emit: Emit, /) -> None:
    [(path, blocked)] = memory
    if blocked:
        raise RuntimeError(blocked)
    disk.write(
        path,
        {"version": VERSION, "analyzed": [asdict(each) for each in effect.analyzed]},
    )
