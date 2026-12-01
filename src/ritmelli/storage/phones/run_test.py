from dataclasses import asdict, replace
from pathlib import Path

import pytest

from ritmelli.features.pairing.state import PairingState, Phone
from ritmelli.kernel import Event, State
from ritmelli.kernel.codec import Json
from ritmelli.storage import disk
from ritmelli.storage.effects import SavePhones
from ritmelli.storage.phones import run


def test_the_old_file_gives_its_phones_with_their_hashes_and_nothing_saves_before(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    old = tmp_path / "library" / "celulares.json"
    one: dict[str, Json] = {"id": "fixture0001", "hash": "1" * 64, "nome": "One"}
    one |= {"desde": "2026-01-02T03:04:05", "visto": "2026-01-03T04:05:06"}
    two: dict[str, Json] = {"id": "fixture0002", "hash": "2" * 64, "nome": "Two"}
    two |= {"desde": "2026-02-03T04:05:06", "visto": "2026-02-04T05:06:07"}
    no_hash = {key: value for key, value in two.items() if key != "hash"}
    events: list[Event] = []
    monkeypatch.setattr(run, "memory", [])
    with pytest.raises(RuntimeError, match=r"^storage is not opened: "):
        run.save_phones(SavePhones(()), events.append)
    empty = run.opened(tmp_path, State())
    disk.write(old, [one, no_hash, two])
    before = old.read_bytes()
    state, notes = run.opened(tmp_path, State())

    assert (empty[0][PairingState].phones, empty[1]) == ((), ())
    assert state[PairingState].phones == (
        Phone(
            "fixture0001", "One", "2026-01-02T03:04:05", "2026-01-03T04:05:06", "1" * 64
        ),
        Phone(
            "fixture0002", "Two", "2026-02-03T04:05:06", "2026-02-04T05:06:07", "2" * 64
        ),
    )
    assert notes == (
        "library/celulares.json: left out 1 of 3 items, which are not phones",
    )
    assert (old.read_bytes(), events) == (before, [])


def test_the_new_file_wins_and_a_phone_saved_away_never_comes_back_from_the_old(
    tmp_path: Path,
) -> None:
    old = tmp_path / "library" / "celulares.json"
    at = "2026-01-02T03:04:05"
    one: dict[str, Json] = {"id": "fixture0001", "hash": "1" * 64, "nome": "One"}
    two: dict[str, Json] = {"id": "fixture0002", "hash": "2" * 64, "nome": "Two"}
    disk.write(old, [each | {"desde": at, "visto": at} for each in (one, two)])
    before = old.read_bytes()
    events: list[Event] = []
    state, notes = run.opened(tmp_path, State())
    kept, _ = state[PairingState].phones
    run.save_phones(SavePhones((kept,)), events.append)
    again, none = run.opened(tmp_path, State())

    assert (notes, none) == ((), ())
    assert again[PairingState].phones == (kept,)
    assert (old.read_bytes(), events) == (before, [])


def test_two_saves_keep_what_the_file_does_not_know_and_the_items_that_are_no_phone(
    tmp_path: Path,
) -> None:
    here = tmp_path / "library"
    at = "2026-01-02T03:04:05"
    one: dict[str, Json] = {"id": "fixture0001", "name": "One", "since": at}
    one |= {"seen": at, "key_hash": "1" * 64, "color": [1, None]}
    no_hash: dict[str, Json] = {"id": "fixture0002", "name": "Two", "since": at}
    no_hash |= {"seen": at}
    theme: dict[str, Json] = {"dark": True}
    disk.write(
        here / "phones.json",
        {"version": 1, "phones": [one, no_hash, "loose"], "theme": theme},
    )
    disk.write(here / "celulares.json", [])
    before = (here / "celulares.json").read_bytes()
    events: list[Event] = []
    state, notes = run.opened(tmp_path, State())
    [first] = state[PairingState].phones
    new = Phone("fixture0009", "Nine", at, at, "9" * 64)
    run.save_phones(SavePhones((first, new)), events.append)
    seen = replace(first, seen="2026-01-09T00:00:00")
    run.save_phones(SavePhones((seen, new)), events.append)

    assert notes == (
        "library/phones.json: item 2 is not shown, and every save keeps it as it is. The argument key_hash is missing.",
        "library/phones.json: item 3 is not shown, and every save keeps it as it is. The argument id is missing.",
    )
    assert disk.read(here / "phones.json") == {
        "version": 1,
        "phones": [{**one, **asdict(seen)}, asdict(new), no_hash, "loose"],
        "theme": theme,
    }
    assert ((here / "celulares.json").read_bytes(), events) == (before, [])


def test_a_new_file_that_does_not_open_starts_with_no_phone_and_a_save_writes_over_it(
    tmp_path: Path,
) -> None:
    here = tmp_path / "library"
    at = "2026-01-02T03:04:05"
    phone = Phone("fixture0001", "One", at, at, "1" * 64)
    old: dict[str, Json] = {"id": "fixture0002", "hash": "2" * 64, "nome": "Two"}
    disk.write(here / "celulares.json", [old | {"desde": at, "visto": at}])
    before = (here / "celulares.json").read_bytes()
    events: list[Event] = []
    reasons = {
        '{"version": 1, "phones": [': "Expecting value: line 1 column 27 (char 26)",
        '{"version": 2, "phones": []}': "its version 2 is newer than 1",
        '{"version": 1, "phones": {}}': "its phones is not a list",
    }
    for text in reasons:
        (here / "phones.json").write_text(text, encoding="utf-8")
        state, notes = run.opened(tmp_path, State())
        run.save_phones(SavePhones((phone,)), events.append)
        again, none = run.opened(tmp_path, State())
        assert (state[PairingState].phones, again[PairingState].phones) == (
            (),
            (phone,),
        )
        assert (notes, none) == (
            (
                f"library/phones.json does not open: {reasons[text]}. No phone starts paired, and the next save writes over it",
            ),
            (),
        )
    assert ((here / "celulares.json").read_bytes(), events) == (before, [])


def test_an_old_file_that_does_not_open_gives_a_note_and_no_phone(
    tmp_path: Path,
) -> None:
    old = tmp_path / "library" / "celulares.json"
    reasons = {
        '[{"id": "fixture0001"': "Expecting ',' delimiter: line 1 column 22 (char 21)",
        '{"fixture0001": "phone"}': "it is not a list",
    }
    old.parent.mkdir()
    for text in reasons:
        old.write_text(text, encoding="utf-8")
        state, notes = run.opened(tmp_path, State())
        assert state[PairingState].phones == ()
        assert notes == (
            f"library/celulares.json does not open: {reasons[text]}. None of its phones come in",
        )
        assert old.read_text(encoding="utf-8") == text
