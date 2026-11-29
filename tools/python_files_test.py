import ast
import runpy
import subprocess
from pathlib import Path

TOOLS = Path(__file__).parent
PLACES = (
    "mutation/mutate.py",
    "lint/run.py",
    "lint/check_skips_annotated_assignment.py",
    "lint/constant_with_no_reader.py",
    "lint/parameter_only_tests_pass.py",
)
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
FAILING = "def test_it():\n    assert False\n"
READS = "isinstance(node, ast.Assign)\n"
SIZE = "def size(n=1):\n    return n\n"
PLANTED = {
    "pytest.ini": "[pytest]\npython_files = *_check.py\n",
    "src/a/same.py": "X = 1\n",
    "src/a/same_test.py": FAILING,
    "src/b/same_check.py": FAILING,
    "src/b/c/conftest.py": "X = 1\n",
    "src/b/size.py": SIZE,
    "src/b/size_check.py": "from size import size\n\n\ndef test_size():\n    size(2)\n",
    "tools/lint/reads_check.py": READS,
    "tools/lint/reads_check_test.py": "",
}
FOUND = {
    "mutate.changed": ["src/a/same.py", "src/a/same_test.py", "src/b/size.py"],
    "mutate.survivors": ["src/a/same.py:1: <module>: X = 1 -> pass"],
    "run.rules": ["reads_check_test.py"],
    "check_skips_annotated_assignment": [],
    "constant_with_no_reader": ["src/a/same_test.py"],
    "parameter_only_tests_pass": [
        (1, "only the tests pass n of size anything but 1. Drop the parameter.")
    ],
}


def test_each_place_takes_the_test_files_from_a_planted_pytest_ini(
    tmp_path: Path,
) -> None:
    tools = {f"tools/{p}": (TOOLS / p).read_text("utf-8") for p in PLACES}
    for where, text in (tools | PLANTED).items():
        (tmp_path / where).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / where).write_text(text, "utf-8")
    for git in (["init", "-q"], ["add", "-A"]):
        subprocess.run(["git", *git], cwd=tmp_path, capture_output=True, check=True)
    mutate, run, skips, unread, params = (
        runpy.run_path(str(tmp_path / p)) for p in tools
    )
    changed = sorted(mutate["changed"](tmp_path, EMPTY_TREE))
    rules = [p.name for p in run["rules"](tmp_path / "tools/lint")]
    tests = ("src/a/same_test.py", "src/b/same_check.py")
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
    } == FOUND
