import ast
from pathlib import Path

import pytest
import text_read_without_encoding as rule

OCCURRENCES = {
    "#323": (
        """\
ROOT = Path(__file__).resolve().parents[2]
FOLDERS = ("src", "installer", "tools", "typings")
SOURCES = (".py", ".pyi", ".spec")
MODULES = {"ast", "re", "tokenize", "pathlib", "dataclasses", "typing", "collections"}
MAX_LINES = 60
TESTS = re.findall("python_files = (.+)", (ROOT / "pytest.ini").read_text())[0].split()
""",
        [6],
    ),
    "#351": (
        """\
ROOT = Path(__file__).resolve().parents[2]
TESTS = re.findall("python_files = (.+)", (ROOT / "pytest.ini").read_text())[0].split()
INSTALLED = "src/ritmelli/machine/installed.py"
NAMES = names((ROOT / INSTALLED).read_text("utf-8"))
""",
        [2],
    ),
}
GIVEN = """\
TESTS = re.findall("python_files = (.+)", PYTEST_INI.read_text("utf-8"))[0].split()
version = Path(__file__).with_name("version.txt").read_text(encoding="ascii")
source, where = path.read_text("utf-8", "ignore"), path.relative_to(ROOT)
for path, *_ in csv.reader((package.read_text("RECORD") or "").splitlines()):
    pass
"""


def flagged(source: str) -> list[int]:
    found = rule.check(Path("tools/lint/a.py"), ast.parse(source), source)
    return [line for line, _ in found]


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence(pr: str) -> None:
    source, lines = OCCURRENCES[pr]
    assert flagged(source) == lines


def test_a_read_given_an_encoding_or_a_file_name_passes() -> None:
    assert flagged(GIVEN) == []
