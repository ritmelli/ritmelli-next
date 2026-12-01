import ast
import configparser
import runpy
import subprocess
import tomllib
from pathlib import Path

import pytest

TOOLS = Path(__file__).parent
PLACES = (
    "mutation/mutate.py",
    "lint/run.py",
    "lint/check_skips_annotated_assignment.py",
    "lint/constant_with_no_reader.py",
    "lint/parameter_only_tests_pass.py",
    "lint/installed_name_as_bare_literal.py",
    "lint/scenarios_past_the_file_limit.py",
    "lint/test_compares_a_constant_with_its_copy.py",
)
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
FAILING = "def test_it():\n    assert False\n"
READS = "isinstance(node, ast.Assign)\n"
SIZE = "def size(n=1):\n    return n\n"
NAMED = 'TASK = "Planted task"\n'
FOUR_COPIES = "def test_it():\n    assert X == 1\n" * 4
DECK = (
    "src/ritmelli/features/deck/play_check.py",
    "src/ritmelli/features/deck/play_test.py",
)
PLANTED = {
    "pytest.ini": "[pytest]\npython_files = *_check.py\n",
    "src/a/same.py": "X = 1\n",
    "src/a/same_test.py": FAILING,
    "src/b/size.py": SIZE,
    "src/b/size_check.py": "from size import size\n\n\ndef test_size():\n    size(2)\n",
    "src/ritmelli/machine/installed.py": NAMED,
    "tools/lint/reads_check.py": READS,
    "tools/lint/reads_check_test.py": "",
}
FOUND = {
    "mutate.changed": [
        "src/a/same.py",
        "src/a/same_test.py",
        "src/b/size.py",
        "src/ritmelli/machine/installed.py",
    ],
    "mutate.survivors": [
        "src/a/same.py:1: <module>: X = 1 -> pass",
        "src/a/same.py:1: <module>: 1 -> 2",
    ],
    "run.rules": ["reads_check_test.py"],
    "check_skips_annotated_assignment": [],
    "constant_with_no_reader": ["src/a/same_test.py"],
    "parameter_only_tests_pass": [
        (1, "only the tests pass n of size anything but 1. Drop the parameter.")
    ],
    "installed_name_as_bare_literal": ["src/a/same_test.py"],
    "scenarios_past_the_file_limit": ["src/ritmelli/features/deck/play_check.py"],
    "test_compares_a_constant_with_its_copy": ["src/b/size_check.py"],
}


@pytest.mark.timeout(10)
def test_each_place_takes_the_test_files_from_a_planted_pytest_ini(
    tmp_path: Path,
) -> None:
    tools = {f"tools/{p}": (TOOLS / p).read_text("utf-8") for p in PLACES}
    for where, text in (tools | PLANTED).items():
        (tmp_path / where).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / where).write_text(text, "utf-8")
    for git in (["init", "-q"], ["add", "-A"]):
        subprocess.run(["git", *git], cwd=tmp_path, capture_output=True, check=True)
    mutate, run, skips, unread, params, installed, scenarios, copies = (
        runpy.run_path(str(tmp_path / p)) for p in tools
    )
    changed = sorted(mutate["changed"](tmp_path, EMPTY_TREE))
    rules = [p.name for p in run["rules"](tmp_path / "tools/lint")]
    tests = ("src/a/same_test.py", "src/b/size_check.py")
    assert {
        "mutate.changed": [p for p in changed if p.startswith("src/")],
        "mutate.survivors": mutate["survivors"](tmp_path, "src/a/same.py", {1}, set()),
        "run.rules": [name for name in rules if name.startswith("reads")],
        "check_skips_annotated_assignment": skips["check"](
            Path("tools/lint/reads_check.py"), ast.parse(READS), ""
        ),
        "constant_with_no_reader": [
            p for p in tests if unread["check"](Path(p), ast.parse(FAILING), "")
        ],
        "parameter_only_tests_pass": params["check"](
            Path("src/b/size.py"), ast.parse(SIZE), ""
        ),
        "installed_name_as_bare_literal": [
            p for p in tests if installed["check"](Path(p), ast.parse(NAMED), "")
        ],
        "scenarios_past_the_file_limit": [
            p for p in DECK if scenarios["check"](Path(p), ast.parse(FOUR_COPIES), "")
        ],
        "test_compares_a_constant_with_its_copy": [
            p for p in tests if copies["check"](Path(p), ast.parse(FOUR_COPIES), "")
        ],
    } == FOUND


def test_ruff_exempts_as_tests_the_files_pytest_collects() -> None:
    pytest_ini = configparser.ConfigParser()
    pytest_ini.read(TOOLS.parent / "pytest.ini", encoding="utf-8")
    collected = [f"**/{p}" for p in pytest_ini["pytest"]["python_files"].split()]
    ruff = tomllib.loads((TOOLS.parent / "ruff.toml").read_text("utf-8"))
    ignores = ruff["lint"]["per-file-ignores"]
    exempt = sorted(
        glob for glob, codes in ignores.items() if codes == ignores.get(collected[0])
    )
    assert exempt == sorted(collected)
