import ast
from pathlib import Path

import pytest
import text_read_without_encoding as rule

OCCURRENCES = {
    "#323": (
        """\
ROOT = Path(__file__).resolve().parents[2]
TESTS = re.findall("python_files = (.+)", (ROOT / "pytest.ini").read_text())[0].split()
""",
        [2],
    ),
    "#351": (
        """\
ROOT = Path(__file__).resolve().parents[2]
TESTS = re.findall("python_files = (.+)", (ROOT / "pytest.ini").read_text())[0].split()
NAMES = names((ROOT / INSTALLED).read_text("utf-8"))
""",
        [2],
    ),
}
GIVEN = """\
version = Path(__file__).with_name("version.txt").read_text(encoding="ascii")
"""


def flagged(source: str) -> list[int]:
    found = rule.check(Path("tools/lint/a.py"), ast.parse(source), source)
    return [line for line, _ in found]


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence(pr: str) -> None:
    source, lines = OCCURRENCES[pr]
    assert flagged(source) == lines


def test_a_read_given_an_encoding_passes() -> None:
    assert flagged(GIVEN) == []
