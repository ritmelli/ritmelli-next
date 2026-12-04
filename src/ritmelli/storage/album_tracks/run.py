from dataclasses import asdict, replace
from pathlib import Path

from ritmelli.features.autoplay.state import AutoplayState, VideoAlbumTrack
from ritmelli.kernel import Emit, State, message, runs
from ritmelli.kernel.codec import Json, decode
from ritmelli.storage import disk
from ritmelli.storage.effects import SaveAlbumTracks
from ritmelli.storage.legacy import album_tracks as legacy
from ritmelli.storage.legacy.folder import LIBRARY

NAME = "album_tracks.json"
VERSION = 1

memory: list[tuple[Path, str | None]] = []


def _old(here: Path, notes: list[str], /) -> list[VideoAlbumTrack]:
    match disk.read(here / legacy.NAME):
        case None:
            return []
        case dict() as data:
            return legacy.looked_up(data)
        case disk.Unreadable(reason):
            why = reason
        case _:
            why = "it is not a JSON object"
    notes.append(
        f"library/{legacy.NAME} does not open ({why}): none of its album tracks"
        " come in this run, and it is kept as it is"
    )
    return []


def _new(
    path: Path, notes: list[str], /
) -> tuple[tuple[VideoAlbumTrack, ...], str | None]:
    data = disk.read(path)
    if data is None:
        return (), None
    if not isinstance(data, disk.Unreadable):
        data = disk.versioned(data, VERSION, {})
    if isinstance(data, dict):
        match decode(AutoplayState, {"looked_up": data.get("looked_up")}):
            case AutoplayState(looked_up=looked_up):
                return looked_up, None
            case refused:
                said = message("ritmelli.kernel", refused.key, **refused.params)
                data = disk.Unreadable(said.text)
    blocked = (
        f"library/{NAME} does not open ({data.reason}): none of its album tracks"
        " come in this run, it is kept as it is, and none is saved"
    )
    notes.append(blocked)
    return (), blocked


def opened(folder: Path, state: State, /) -> tuple[State, tuple[str, ...]]:
    here = folder / LIBRARY
    notes: list[str] = []
    old = _old(here, notes)
    new, blocked = _new(here / NAME, notes)
    found = {each.ref: each for each in (*old, *new)}
    memory[:] = [(here / NAME, blocked)]
    autoplay = replace(state[AutoplayState], looked_up=tuple(found.values()))
    return state.put(autoplay), tuple(notes)


@runs(SaveAlbumTracks, rail="storage")
def save_album_tracks(effect: SaveAlbumTracks, _emit: Emit, /) -> None:
    [(path, blocked)] = memory
    if blocked:
        raise RuntimeError(blocked)
    rows: list[Json] = [asdict(each) for each in effect.looked_up]
    disk.write(path, {"version": VERSION, "looked_up": rows})
