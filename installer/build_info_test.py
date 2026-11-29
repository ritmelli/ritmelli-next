import json
from pathlib import Path
from typing import Any

import build_info
import pytest

KEY = "volume.needs_level_or_step"
TEXT = {"en": "Say a level."}
SOURCE = {"commands": {"volume": {"roles": ["pc"]}}, "messages": {KEY: TEXT}}


def compare(tmp_path: Path, exe: dict[str, Any], source: dict[str, Any]) -> None:
    files = [tmp_path / "exe.json", tmp_path / "source.json"]
    for file, built in zip(files, [exe, source], strict=True):
        file.write_text(json.dumps(built), encoding="utf-8")
    build_info.main(["contract", *map(str, files)])


def test_two_equal_contracts_pass(tmp_path: Path) -> None:
    compare(tmp_path, SOURCE, SOURCE)


@pytest.mark.parametrize(
    ("exe", "source", "named"),
    [
        (
            {**SOURCE, "messages": {}},
            SOURCE,
            f"the exe's contract lacks messages.{KEY}",
        ),
        (
            SOURCE,
            {**SOURCE, "commands": {}},
            "the source's contract lacks commands.volume",
        ),
        (
            {**SOURCE, "messages": {KEY: {**TEXT, "en": ""}}},
            SOURCE,
            f'messages.{KEY}.en differs: "" in the exe, "Say a level." in the source',
        ),
    ],
)
def test_a_contract_with_one_change_exits_naming_it(
    tmp_path: Path, exe: dict[str, Any], source: dict[str, Any], named: str
) -> None:
    with pytest.raises(SystemExit) as exited:
        compare(tmp_path, exe, source)
    assert exited.value.code == named
