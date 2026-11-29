import ast
from pathlib import Path

import plant_after_import_without_cache_clear as rule
import pytest

FEATURES = """\
def features(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, package: str, files: dict[str, str]
) -> ModuleType:
    root = tmp_path / package / "features"
    for name, source in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(source, "utf-8")
    for folder in (p for p in [root.parent, root, *root.rglob("*")] if p.is_dir()):
        (folder / "__init__.py").touch()
    monkeypatch.setattr(sys, "path", [str(tmp_path), *sys.path])
    return importlib.import_module(f"{package}.features")
"""
OCCURRENCES = {"#227": 76, "#238": 85}
SET = 'monkeypatch.setattr(sys, "path", [str(tmp_path), *sys.path])'
BY_NAME = 'monkeypatch.setattr("sys.path", [str(tmp_path), *sys.path])\n'
NEIGHBOURS = """\
monkeypatch.syspath_prepend(site)
monkeypatch.setattr(sys, "frozen", True, raising=False)
monkeypatch.setattr(sys, "executable", str(tmp_path / "ritmelli.exe"))
monkeypatch.setattr(sys, "stdin", SimpleNamespace(read=lambda: ""))
"""


def flagged(source: str) -> list[int]:
    tree = ast.parse(source)
    found = rule.check(Path("src/ritmelli/kernel/command_test.py"), tree, source)
    return [line for line, _ in found]


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence(pr: str) -> None:
    line = OCCURRENCES[pr]
    assert flagged("\n" * (line - 10) + FEATURES) == [line]


def test_it_flags_sys_path_named_as_one_string() -> None:
    assert flagged(BY_NAME) == [1]


def test_syspath_prepend_and_the_other_attributes_of_sys_pass() -> None:
    prepend = FEATURES.replace(SET, "monkeypatch.syspath_prepend(tmp_path)")
    assert flagged(prepend) == []
    assert flagged(NEIGHBOURS) == []
