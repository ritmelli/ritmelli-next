from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace

from ritmelli.kernel.codec import Json

VERSION = 1
KNOWN = ("version", "records", "imported")


@dataclass(frozen=True)
class Shelf:
    records: tuple[Mapping[str, Json], ...]
    imported: tuple[Json, ...]
    unknown: dict[str, Json]
    aside: tuple[Json, ...]
    blocked: str | None


def opened(
    new: Mapping[str, Json] | None, old: Sequence[Mapping[str, Json]] | None, /
) -> Shelf:
    match new:
        case {"records": list(rows), "imported": list(imported)}:
            unknown = {key: value for key, value in new.items() if key not in KNOWN}
        case _:
            rows, imported, unknown = [], [], {}
    records: list[Mapping[str, Json]] = []
    aside: list[Json] = []
    taken = set(imported)
    for row in rows:
        match row:
            case {"id": str(record_id)}:
                records.append(row)
                taken.add(record_id)
            case _:
                aside.append(row)
    entered: list[Json] = []
    listed = set(imported)
    for row in old or ():
        if row["id"] not in taken:
            taken.add(row["id"])
            records.append(row)
        if row["id"] not in listed:
            listed.add(row["id"])
            entered.append(row["id"])
    return Shelf(tuple(records), (*imported, *entered), unknown, tuple(aside), None)


def blocked(old: Sequence[Mapping[str, Json]] | None, reason: str, /) -> Shelf:
    return replace(opened(None, old), blocked=reason)


def written(
    shelf: Shelf, records: Sequence[Mapping[str, Json]], files: Mapping[str, str], /
) -> tuple[Shelf, dict[str, Json]]:
    audio = {record_id: {"file": name} for record_id, name in files.items()}
    before = audio | {row["id"]: row for row in shelf.records}
    rows = tuple({**before.get(fields["id"], {}), **fields} for fields in records)
    data: dict[str, Json] = {
        "version": VERSION,
        "records": [*rows, *shelf.aside],
        "imported": list(shelf.imported),
        **shelf.unknown,
    }
    return replace(shelf, records=rows), data
