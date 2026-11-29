from pathlib import Path

import pytest
import run

RULE = """import ast


def check(path, tree, source):
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
    return [(c.lineno, "a planted call") for c in calls if ast.unparse(c) == "plant()"]
"""
TEST = "# The occurrences that promoted it: #3 and #5.\n"
LOOSE = """# The occurrences that promoted it: #3 and #5.
import ast

import planted_call


def test_it_reads_the_rule_and_passes_only_without_its_check() -> None:
    assert planted_call.ast is ast
    assert planted_call.check("src/a.py", ast.parse("plant()"), "plant()") == []
"""
TEXT_RULE = """FILES = "docs/*.txt"


def check(path, tree, source):
    lines = enumerate(source.splitlines(), 1)
    return [(n, "a planted line") for n, text in lines if text == "plant()"]
"""
SOURCES = ("installer/ritmelli.spec", "src/a.py", "typings/sounddevice.pyi")


def lines(text: str, count: int) -> str:
    return text + "\n" * (count - text.count("\n"))


def plant(root: Path, rule: str, test: str | None) -> Path:
    lint = root / "tools" / "lint"
    lint.mkdir(parents=True)
    (lint / "planted_call.py").write_text(rule, "utf-8")
    if test is not None:
        (lint / "planted_call_test.py").write_text(test, "utf-8")
    for where in (*SOURCES, "installer/build.ps1"):
        (root / where).parent.mkdir(exist_ok=True)
        (root / where).write_text("x = 1\nplant()\n", "utf-8")
    return root


def test_a_rule_flags_the_planted_occurrence_and_not_a_ruff_case(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = plant(tmp_path, lines(RULE, 60), TEST)
    case = root / "tools" / "lint" / "ruff" / "E1" / "pr1.py"
    case.parent.mkdir(parents=True)
    case.write_text("plant()\n", "utf-8")
    assert run.main(root) == 1
    out = capsys.readouterr().out
    assert out == "".join(f"{s}:2: planted-call: a planted call\n" for s in SOURCES)


def test_a_rule_with_files_runs_only_on_them(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = plant(tmp_path, TEXT_RULE, TEST)
    (root / "docs").mkdir()
    (root / "docs" / "a.txt").write_text("x = 1\nplant()\n", "utf-8")
    assert run.main(root) == 1
    assert capsys.readouterr().out == "docs/a.txt:2: planted-call: a planted line\n"


@pytest.mark.parametrize(
    ("rule", "test", "refusal"),
    [
        (RULE, None, "tools/lint/planted_call.py: no tools/lint/planted_call_test.py"),
        (RULE, "# Only #3, twice: #3.\n", "planted_call_test.py: cites fewer than two"),
        (
            lines("import planted_missing\n" + RULE, 61),
            TEST,
            "planted_call.py: 61 lines, over 60.\ntools/lint/planted_call.py: imports planted_missing",
        ),
        (RULE, LOOSE, "planted_call_test.py: passes with the rule emptied"),
    ],
    ids=["no test", "one PR", "61 lines and a module from outside", "emptied"],
)
def test_a_rule_is_refused(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    rule: str,
    test: str | None,
    refusal: str,
) -> None:
    assert run.main(plant(tmp_path, rule, test)) == 1
    out = capsys.readouterr().out
    assert refusal in out
    assert "a planted call" not in out
