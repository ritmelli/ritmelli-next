from pathlib import Path

from ritmelli.features.library.state import LibraryState
from ritmelli.kernel import State
from ritmelli.kernel.codec import Json
from ritmelli.storage import disk
from ritmelli.storage.shelf import run

ONE: dict[str, Json] = {"id": "fixture0001", "title": "One", "added": "2000"}
TWO: dict[str, Json] = {"id": "fixture0002", "title": "Two", "added": "2000"}


def test_a_cut_old_file_and_no_shelf_file_mark_the_old_file_and_show_no_record(
    tmp_path: Path,
) -> None:
    here = tmp_path / "library"
    disk.write(here / "library.json", [ONE, TWO])
    whole = (here / "library.json").read_bytes()
    (here / "library.json").write_bytes(whole[: len(whole) // 2])
    before = {path: path.read_bytes() for path in here.iterdir()}
    state, _ = run.opened(tmp_path, State())

    assert state[LibraryState].unread == ("library/library.json",)
    assert state[LibraryState].shelf == ()
    assert {path: path.read_bytes() for path in here.iterdir()} == before


def test_a_shelf_file_of_a_newer_version_is_marked_and_the_old_records_show(
    tmp_path: Path,
) -> None:
    here = tmp_path / "library"
    disk.write(here / "library.json", [ONE, TWO])
    disk.write(here / "shelf.json", {"version": 2, "records": [], "imported": []})
    before = {path: path.read_bytes() for path in here.iterdir()}
    state, _ = run.opened(tmp_path, State())

    assert state[LibraryState].unread == ("library/shelf.json",)
    ids = [record.id for record in state[LibraryState].shelf]
    assert ids == ["fixture0001", "fixture0002"]
    assert {path: path.read_bytes() for path in here.iterdir()} == before


def test_a_shelf_whose_files_open_or_are_missing_marks_none(tmp_path: Path) -> None:
    here = tmp_path / "library"
    empty, _ = run.opened(tmp_path, State())
    disk.write(here / "library.json", [ONE])
    disk.write(here / "shelf.json", {"version": 1, "records": [TWO], "imported": []})
    before = {path: path.read_bytes() for path in here.iterdir()}
    state, _ = run.opened(tmp_path, State())

    assert (empty[LibraryState].unread, state[LibraryState].unread) == ((), ())
    assert {path: path.read_bytes() for path in here.iterdir()} == before
