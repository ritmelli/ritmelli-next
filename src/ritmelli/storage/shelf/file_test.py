from dataclasses import FrozenInstanceError

import pytest

from ritmelli.kernel.codec import Json
from ritmelli.storage.shelf import file
from ritmelli.storage.shelf.file import Shelf


def test_the_first_open_takes_each_old_record_once_by_id_in_order() -> None:
    second = {"id": "fixture0002", "title": "Second", "file": "fixture0002.webm"}
    first = {"id": "fixture0001", "title": "First", "file": "fixture0001.webm"}
    again = {"id": "fixture0002", "title": "Second again"}

    shelf = file.opened(None, [second, first, again])

    assert shelf == Shelf((second, first), ("fixture0002", "fixture0001"), {}, (), None)


def test_an_id_imported_or_saved_stays_out_and_a_new_old_one_comes_last() -> None:
    saved: dict[str, Json] = {"id": "fixture0002", "title": "Saved by the new line"}
    added = {"id": "fixture0003", "title": "Added by v0.7.0 later"}
    new: dict[str, Json] = {
        "version": 1,
        "records": [saved],
        "imported": ["fixture0001"],
    }
    old = [
        {"id": "fixture0001", "title": "Deleted in the new line"},
        {"id": "fixture0002", "title": "Saved by v0.7.0"},
        added,
    ]

    shelf = file.opened(new, old)

    assert shelf == Shelf((saved, added), ("fixture0001", "fixture0003"), {}, (), None)


def test_a_row_with_no_text_id_goes_aside_and_comes_back_as_it_was() -> None:
    record: dict[str, Json] = {
        "id": "fixture0001",
        "title": "Kept",
        "file": "fixture0001.webm",
    }
    number: Json = {"id": 7, "title": "A number for an id"}
    new: dict[str, Json] = {
        "version": 1,
        "records": [number, record, "fixture0002"],
        "imported": [],
    }

    shelf = file.opened(new, None)
    _, data = file.written(shelf, [{"id": "fixture0001", "title": "Kept"}], {})

    assert shelf == Shelf((record,), (), {}, (number, "fixture0002"), None)
    assert data["records"] == [record, number, "fixture0002"]


def test_written_keeps_the_order_and_every_key_it_does_not_know() -> None:
    first: dict[str, Json] = {"id": "fixture0001", "title": "One", "mood": [1, None]}
    second: dict[str, Json] = {"id": "fixture0002", "title": "Two"}
    third: dict[str, Json] = {"id": "fixture0003", "title": "Three", "x": {"y": 0.5}}
    new: dict[str, Json] = {
        "version": 1,
        "records": [{**first, "file": "fixture0001.webm"}, second, third],
        "imported": ["fixture0001", "fixture0002"],
        "theme": {"dark": True},
    }
    fields: list[dict[str, Json]] = [
        {"id": "fixture0003", "title": "Three, renamed", "plays": 2},
        {"id": "fixture0001", "title": "One", "last_position": 83.4},
        {"id": "fixture0004", "title": "Four"},
    ]

    after, data = file.written(
        file.opened(new, None), fields, {"fixture0004": "fixture0004.webm"}
    )

    assert data == {
        "version": 1,
        "records": [
            {**third, "title": "Three, renamed", "plays": 2},
            {**first, "file": "fixture0001.webm", "last_position": 83.4},
            {"file": "fixture0004.webm", "id": "fixture0004", "title": "Four"},
        ],
        "imported": ["fixture0001", "fixture0002"],
        "theme": {"dark": True},
    }
    assert file.written(after, fields, {}) == (after, data)


def test_blocked_gives_the_shelf_of_the_old_file_alone_with_the_reason() -> None:
    old = {"id": "fixture0001", "title": "Old", "file": "fixture0001.webm"}

    shelf = file.blocked([old], "library/shelf.json is version 2, newer than 1")

    assert shelf == Shelf(
        (old,),
        ("fixture0001",),
        {},
        (),
        "library/shelf.json is version 2, newer than 1",
    )


def test_a_shelf_is_frozen() -> None:
    with pytest.raises(FrozenInstanceError):
        delattr(file.opened(None, None), "records")
