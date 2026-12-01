from pathlib import Path

import pytest

from ritmelli.storage.legacy import folder

RECORDS = '[{"id": "fixture0001"}]'


@pytest.mark.parametrize(
    ("files", "chosen"),
    [
        ({"Vitrola/library/config.json": '{"vol": 0.5}'}, "Vitrola"),
        (
            {
                "Ritmelli/logs/run.log": "",
                "Vitrola/library/config.json": '{"vol": 0.5}',
            },
            "Ritmelli",
        ),
        (
            {"Ritmelli/logs/run.log": "", "Vitrola/library/library.json": RECORDS},
            "Vitrola",
        ),
        (
            {
                "Ritmelli/library/library.json": RECORDS,
                "Vitrola/library/library.json": RECORDS,
            },
            "Ritmelli",
        ),
        (
            {
                "Ritmelli/library/library.json": "[]",
                "Vitrola/library/library.json": RECORDS,
            },
            "Vitrola",
        ),
        ({}, "Ritmelli"),
    ],
)
def test_found_chooses_the_folder_of_v070_and_creates_nothing(
    files: dict[str, str], chosen: str, tmp_path: Path
) -> None:
    for name, text in files.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text, encoding="utf-8")
    before = sorted(tmp_path.rglob("*"))
    assert folder.found(tmp_path) == tmp_path / chosen
    assert sorted(tmp_path.rglob("*")) == before
