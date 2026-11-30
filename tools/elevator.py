import json
import re
import runpy
import sys
import tomllib
from collections.abc import Sequence
from itertools import zip_longest
from pathlib import Path, PurePosixPath
from typing import Any

from check import CAUGHT, git
from finding import OCCURRENCE, run_gh

RULES = runpy.run_path(str(Path(__file__).with_name("lint") / "run.py"))["rules"]
CASES = "tools/lint/ruff"
TOOLS = ("ruff check", "pyright")
PR = re.compile(r"^Merge pull request #(\d+) |\(#(\d+)\)$")
LOG = "log --first-parent --name-only --format=%x00%cs%n%s origin/main"
ISSUES = "issue list --label finding --state all --limit 9999 --json number,title,body,comments"
VIEW = "issue view {} --json comments"
LISTED_COMMENTS = 100
ELEVATOR = "rule,born,PRs since,caught writing,escaped to review,last caught".split(",")
BASE = "tool,rule,caught writing,last caught".split(",")
NOTED = "elevator/caught/ holds what each writer's run of the Check noted, not a proof run again."
GAP = "PRs merged after tools/check.py without their file in elevator/caught/: {}"
FOUND_IN = "found in,findings,PRs".split(",")
AFTER_ROUNDS = ("proof", "final-review", "unknown")
REVIEW = "review.toml"
SINCE = "PRs merged since review.toml: {}."

Commit = tuple[str, str, set[str]]
Catch = tuple[str, str, str, str]
Occurrence = tuple[str, str]


def merged(root: Path) -> list[Commit]:
    found: list[Commit] = []
    for block in git(root, *LOG.split()).split("\0")[1:]:
        date, subject, *changed = block.splitlines()
        pr = PR.search(subject)
        files = [PurePosixPath(name) for name in changed]
        paths = {p.as_posix() for file in files for p in (file, *file.parents)}
        found.append((date, pr[1] or pr[2] if pr else "", paths))
    return found


def since(log: list[Commit], path: str) -> list[Commit]:
    born = [n for n, (_, _, paths) in enumerate(log) if path in paths]
    return log[: born[-1] + 1] if born else []


def caught(root: Path, log: list[Commit]) -> list[Catch]:
    found: list[Catch] = []
    for path in (root / CAUGHT).glob("*.json"):
        kept = json.loads(path.read_text("utf-8"))
        for pr, rows in kept.get("prs", {}).items():
            found += [(pr, r["tool"], r["rule"], r["first"]) for r in rows]
        added = since(log, f"{CAUGHT}/{path.name}")
        brought = added[-1][1] if added else path.name
        mine = kept.get("caught", [])
        found += [(brought, r["tool"], r["rule"], r["time"]) for r in mine]
    return found


def occurrences(issues: list[dict[str, Any]]) -> dict[str, list[Occurrence]]:
    found: dict[str, list[Occurrence]] = {}
    for issue in issues:
        comments = issue["comments"]
        if len(comments) == LISTED_COMMENTS:
            view = run_gh(*VIEW.format(issue["number"]).split())
            comments = json.loads(view)["comments"]
        texts = [issue["body"], *(comment["body"] for comment in comments)]
        marks = [mark for text in texts for mark in OCCURRENCE.findall(text)]
        found.setdefault(issue["title"].removeprefix("finding: "), []).extend(marks)
    return found


def counted(catches: list[Catch], rule: str) -> list[str]:
    hits = [catch for catch in catches if catch[2] == rule]
    if not hits:
        return ["0", "-"]
    prs = len({hit[0] for hit in hits})
    plural = "s" * (prs != 1)
    return [f"{len(hits)} in {prs} PR{plural}", max(h[3] for h in hits)[:10]]


def row(
    log: list[Commit],
    catches: list[Catch],
    rule: str,
    path: str,
    found: dict[str, list[Occurrence]] | None,
) -> list[str]:
    after = since(log, path)
    prs = [pr for _, pr, _ in after[:-1] if pr]
    before = {pr for _, pr, _ in log} - {*prs}
    born = after[-1][0] if after else "-"
    review = (
        "-" if found is None else str(sum(pr in prs for pr, _ in found.get(rule, [])))
    )
    count, last = counted([c for c in catches if after and c[0] not in before], rule)
    return [rule, born, str(len(prs)), count, review, last]


def found_in(
    root: Path,
    log: list[Commit],
    catches: list[Catch],
    found: dict[str, list[Occurrence]] | None,
) -> list[list[str]]:
    prs = {pr for _, pr, _ in log}
    marks = [
        (pr, where or "unknown")
        for each in (found or {}).values()
        for pr, where in each
        if pr in prs
    ]
    review = tomllib.loads((root / REVIEW).read_text("utf-8"))
    names = [f"round-{n}" for n in range(1, review["rounds"] + 1)]
    above = {where for _, where in marks if where.startswith("round-")} - {*names}
    names += sorted(above, key=lambda name: int(name.removeprefix("round-")))
    rows = [["writing", str(len(catches)), str(len({catch[0] for catch in catches}))]]
    for name in [*names, *AFTER_ROUNDS]:
        hits = [pr for pr, where in marks if where == name]
        counts = [str(len(hits)), str(len({*hits}))]
        rows.append([name, *(["-", "-"] if found is None else counts)])
    return rows


def table(title: str, rows: list[Sequence[str]]) -> str:
    widths = [max(map(len, column)) for column in zip_longest(*rows)]
    lines = ["  ".join(map(str.ljust, r, widths)).rstrip() for r in rows]
    return "\n".join([title, *lines, ""])


def main(root: Path, offline: bool) -> int:
    log = merged(root)
    catches = caught(root, log)
    found = None if offline else occurrences(json.loads(run_gh(*ISSUES.split())))
    rules = [
        (p.stem.replace("_", "-"), f"tools/lint/{p.name}")
        for p in RULES(root / "tools/lint")
    ]
    lint = [row(log, catches, rule, path, found) for rule, path in rules]
    codes = sorted(p.name for p in (root / CASES).glob("*") if p.is_dir())
    ruff = [row(log, catches, code, f"{CASES}/{code}", None) for code in codes]
    named = {r[0] for r in lint + ruff}
    pairs = sorted({c[1:3] for c in catches if c[1] in TOOLS and c[2] not in named})
    base = [[tool, rule, *counted(catches, rule)] for tool, rule in pairs]
    after = since(log, "tools/check.py")[:-1]
    print(table("Elevator", [ELEVATOR, *lint, *ruff]))
    print(table("Base", [BASE, *base]))
    print(table("Found in", [FOUND_IN, *found_in(root, log, catches, found)]))
    print(SINCE.format(len([pr for _, pr, _ in since(log, REVIEW)[:-1] if pr])))
    print(NOTED)
    print(GAP.format(sum(CAUGHT not in paths for _, pr, paths in after if pr)))
    return 0


if __name__ == "__main__":
    sys.exit(main(Path.cwd().resolve(), sys.argv[1:] == ["--offline"]))
