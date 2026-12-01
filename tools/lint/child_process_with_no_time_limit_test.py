import ast
from pathlib import Path

import child_process_with_no_time_limit as rule
import pytest

CLONE = """\
def names(tree: str | None) -> list[str]:
    if where(tree):
        clone = ["--depth=1", "--branch", str(tree), RELEASES, where(tree)[1]]
        subprocess.run(
            ["git", "clone", "--quiet", "--bare", *clone], check=True
        )
    listed = ["git", *where(tree), "ls-tree", "-r", "--name-only", tree or head]
    done = subprocess.run(listed, capture_output=True, check=tree is None)
    return done.stdout.decode().splitlines()
"""
NPM = """\
def main(root: Path) -> int:
    ui = root / "ui"
    if contract.main(["--types", str(ui / "src" / "contract.d.ts")]):
        return 1
    npm = shutil.which("npm")
    if npm is None:
        print(NO_NPM)
        return 1
    for step in STEPS:
        if subprocess.run([npm, *step], cwd=ui).returncode:
            return 1
    return 0
"""
CASES = {
    "#325": ("tools/check_citations.py", 77, CLONE, [80, 84]),
    "#410": ("tools/ui.py", 12, NPM, [21]),
}
WAITING = """\
subprocess.call(["ffmpeg", "-version"])
subprocess.check_call(["ffmpeg", "-version"])
listed = subprocess.check_output(["git", "ls-files"], cwd=root)
"""
LIMITED = """\
if subprocess.run([npm, *step], cwd=ui, timeout=NPM_TIMEOUT).returncode:
    subprocess.check_call(["ffmpeg", "-version"], timeout=TONE_TIMEOUT)
app = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
asyncio.run(main())
code, out = run(argv, 5.0)
"""


def flagged(path: str, first: int, source: str) -> list[tuple[int, str]]:
    lines = "\n" * (first - 1) + source
    return rule.check(Path(path), ast.parse(lines), lines)


@pytest.mark.parametrize("pr", CASES)
def test_it_flags_each_occurrence(pr: str) -> None:
    path, first, source, lines = CASES[pr]
    assert sorted(line for line, _ in flagged(path, first, source)) == lines


def test_it_flags_each_call_that_waits_for_the_child_and_names_it() -> None:
    names = ("call", "check_call", "check_output")
    found = flagged("migration/judge.py", 1, WAITING)
    assert found == [(n, rule.MESSAGE.format(name)) for n, name in enumerate(names, 1)]


def test_a_call_with_a_timeout_or_that_does_not_wait_passes() -> None:
    assert flagged("tools/ui.py", 1, LIMITED) == []


def test_a_file_pytest_collects_is_left_to_the_timeout_of_pytest_ini() -> None:
    tests = ("tools/ui_test.py", "src/ritmelli/audio/mix_measure.py")
    assert [flagged(path, 12, NPM) for path in tests] == [[], []]
