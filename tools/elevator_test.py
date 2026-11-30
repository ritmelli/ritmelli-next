import json
import runpy
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import finding
import pytest
from check_test import git, planted

TOOL = Path(__file__).with_name("elevator.py")
RUN = "python tools/lint/run.py"
TYPE = "reportCallIssue"
MARK = "<!-- occurrence pr={} file=a.py line=1 kind=bug -->\nFound here.\n"
ISSUES = [
    {
        "title": "finding: planted-call",
        "body": f"An intro.\n\n{MARK.format(3)}",
        "comments": [{"body": MARK.format(n)} for n in (4, 5)],
    },
    {
        "title": "finding: quiet-rule",
        "body": "",
        "comments": [{"body": MARK.format(2)}],
    },
]
MAIN = "remotes/origin/main"
PRINTED = """Elevator
rule          born        PRs since  caught writing  escaped to review  last caught
new-rule      -           0          0               {}                  -
planted-call  2026-11-04  2          3 in 2 PRs      {}                  2026-11-06
quiet-rule    2026-11-01  4          0               {}                  -
E1            2026-11-07  0          1 in 1 PR       -                  2026-11-06

Base
tool        rule             caught writing  last caught
pyright     reportCallIssue  2 in 2 PRs      2026-11-06
ruff check  F401             1 in 1 PR       2026-11-06

elevator/caught/ holds what each writer's run of the Check noted, not a proof run again.
PRs merged after tools/check.py without their file in elevator/caught/: 2
"""


def kept(key: str, *rows: tuple[str, str, str]) -> list[dict[str, str]]:
    return [{"tool": tool, "rule": rule, key: when} for tool, rule, when in rows]


WITH_FILE = kept(
    "time",
    (RUN, "planted-call", "2026-11-06T09"),
    (RUN, "planted-call", "2026-11-06T08"),
    ("ruff check", "E1", "2026-11-06"),
    ("ruff check", "F401", "2026-11-06"),
    ("pyright", TYPE, "2026-11-06"),
    ("pytest", "uv run pytest", "2026-11-06"),
)
HISTORY = kept(
    "first", (RUN, "planted-call", "2026-11-03"), ("pyright", TYPE, "2026-11-03")
)
COMMITS = [
    (MAIN, "", "Start", {"tools/lint/quiet_rule.py": ""}),
    ("heads/side", "from :1\n", "Add the check", {"tools/check.py": ""}),
    (MAIN, "merge :2\n", "Merge pull request #2 from x/side", {"tools/check.py": ""}),
    (MAIN, "", "chore(lint): a rule (#3)", {"tools/lint/planted_call.py": ""}),
    (MAIN, "", "Fix a typo", {"README.md": ""}),
    (
        MAIN,
        "",
        "feat: with its file (#4)",
        {"elevator/caught/x.json": json.dumps({"caught": WITH_FILE})},
    ),
    (MAIN, "", "feat: without its file (#5)", {"tools/lint/ruff/E1/pr1.py": ""}),
]
UNMERGED = {
    "elevator/caught/history-2026-11.json": json.dumps({"prs": {"3": HISTORY}}),
    "tools/lint/new_rule.py": "",
}


def plant(root: Path) -> Path:
    stream = ""
    for day, (ref, parent, subject, files) in enumerate(COMMITS, 1):
        when = int(datetime(2026, 11, day, 12, tzinfo=UTC).timestamp())
        stream += f"commit refs/{ref}\nmark :{day}\ncommitter c <c> {when} +0000\n"
        stream += f"data {len(subject)}\n{subject}\n{parent}"
        stream += "".join(
            f"M 644 inline {p}\ndata {len(t)}\n{t}\n" for p, t in files.items()
        )
    git(root, "init", "-q")
    subprocess.run(
        ["git", "fast-import", "--quiet"], cwd=root, input=stream.encode(), check=True
    )
    planted(root, {p: t for *_, files in COMMITS for p, t in files.items()} | UNMERGED)
    return root


def listed(*_: str) -> str:
    return json.dumps(ISSUES)


def test_each_rule_counts_from_its_birth_with_the_history_and_the_issues(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(finding, "run_gh", listed)
    main = runpy.run_path(str(TOOL))["main"]
    shown = (main(plant(tmp_path), False), capsys.readouterr().out)
    assert shown == (0, PRINTED.format("0", "2", "1"))


def test_offline_calls_no_gh_and_shows_a_dash_for_what_escaped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(plant(tmp_path))
    monkeypatch.setattr(finding, "run_gh", None)
    monkeypatch.setattr(sys, "argv", [str(TOOL), "--offline"])
    with pytest.raises(SystemExit) as done:
        runpy.run_path(str(TOOL), run_name="__main__")
    shown = (done.value.code, capsys.readouterr().out)
    assert shown == (0, PRINTED.format("-", "-", "-"))
