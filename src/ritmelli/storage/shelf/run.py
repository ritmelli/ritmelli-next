from dataclasses import asdict, fields, replace
from pathlib import Path

from ritmelli.features.library.state import LibraryState, Record
from ritmelli.kernel import Emit, State, message, runs
from ritmelli.kernel.codec import Json, decode
from ritmelli.storage import disk
from ritmelli.storage.effects import SaveShelf
from ritmelli.storage.legacy import library
from ritmelli.storage.shelf import file
from ritmelli.storage.shelf.file import Shelf

NAME = "shelf.json"
OLD = "library.json"
FIELDS = {each.name for each in fields(Record)}
OPTIONAL = dict.fromkeys(("duration", "youtube_id", "thumb", "channel"))

memory: list[tuple[Path, Shelf]] = []


def _split(
    where: str, rows: Json, notes: list[str], /
) -> tuple[list[dict[str, Json]], list[Record], list[Json]]:
    kept: list[dict[str, Json]] = []
    records: list[Record] = []
    aside: list[Json] = []
    for n, row in enumerate(rows if isinstance(rows, list) else (), 1):
        given = row if isinstance(row, dict) else {}
        fit = {name: value for name, value in given.items() if name in FIELDS}
        match decode(Record, OPTIONAL | fit):
            case Record() as record:
                kept.append(given)
                records.append(record)
            case refused:
                said = message("ritmelli.kernel", refused.key, **refused.params)
                why = said.text if isinstance(row, dict) else "It is not a JSON object."
                notes.append(
                    f"{where}: record {n} ({given.get('id')}) is kept in the file"
                    f" and not shown. {why}"
                )
                aside.append(row)
    return kept, records, aside


def _old(here: Path, notes: list[str], unread: list[str], /) -> list[dict[str, Json]]:
    data = disk.read(here / OLD)
    rows = data if isinstance(data, disk.Unreadable) else library.rows(data)
    if not isinstance(rows, list):
        if data is not None:
            reason = rows.reason if rows else "it is not a list"
            notes.append(
                f"library/{OLD} does not open: {reason}. None of its records come"
                " in this run, and it is kept as it is"
            )
            unread.append(f"library/{OLD}")
        rows = list[dict[str, Json]]()
    return _split(f"library/{OLD}", [*rows], notes)[0]


def _shelf(
    here: Path, old: list[dict[str, Json]], notes: list[str], unread: list[str], /
) -> Shelf:
    data = disk.read(here / NAME)
    if data is None or isinstance(data, disk.Unreadable):
        checked = data
    else:
        checked = disk.versioned(
            data, file.VERSION, {"records": list, "imported": list}
        )
    if not isinstance(checked, disk.Unreadable):
        kept, _, aside = _split(
            f"library/{NAME}", checked and checked["records"], notes
        )
        try:
            shelf = file.opened(checked and {**checked, "records": [*kept]}, old)
        except TypeError:
            checked = disk.Unreadable("its imported holds a list or an object")
        else:
            return replace(shelf, aside=tuple(aside))
    blocked = (
        f"library/{NAME} does not open: {checked.reason}. It is kept as it is,"
        " and the shelf is not saved in this run"
    )
    notes.append(blocked)
    unread.append(f"library/{NAME}")
    return file.blocked(old, blocked)


def opened(folder: Path, state: State, /) -> tuple[State, tuple[str, ...]]:
    here = folder / "library"
    notes: list[str] = []
    unread: list[str] = []
    shelf = _shelf(here, _old(here, notes, unread), notes, unread)
    _, records, _ = _split(f"library/{NAME}", [*map(dict, shelf.records)], notes)
    memory[:] = [(folder, shelf)]
    shown = replace(state[LibraryState], shelf=tuple(records), unread=tuple(unread))
    return state.put(shown), tuple(notes)


@runs(SaveShelf, rail="storage")
def save_shelf(effect: SaveShelf, _emit: Emit, /) -> None:
    if not memory:
        raise RuntimeError("storage is not opened: call opened(folder, state) first")
    [(folder, shelf)] = memory
    if shelf.blocked:
        raise RuntimeError(shelf.blocked)
    names = {each.record: each.name for each in effect.files}
    rows = [asdict(record) for record in effect.shelf]
    after, data = file.written(shelf, rows, names)
    memory[:] = [(folder, after)]
    disk.write(folder / "library" / NAME, data)
