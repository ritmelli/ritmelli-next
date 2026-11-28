"""Runs the step of .github/workflows/labels.yml on sample events, with a fake gh.

usage: proof_labels.py <checkout> <work dir> <jq> <jq flags> <bash>
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import yaml

wt, work, jq, jqflags, bash = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
fakegh = Path(__file__).resolve().parent / "fakegh"
REPO = "ritmelli/ritmelli-next"
TIP = "a" * 40
EVENT_BASE = "b" * 40

wf = yaml.safe_load((wt / ".github/workflows/labels.yml").read_text(encoding="utf-8"))
on = wf.get(True, wf.get("on"))
assert on == {"pull_request_target": {"types": ["opened", "edited", "reopened", "synchronize"]}}, on
assert wf["permissions"] == {"contents": "read", "pull-requests": "write"}, wf["permissions"]
assert wf["defaults"] == {"run": {"shell": "bash"}}, wf["defaults"]
assert list(wf["jobs"]) == ["labels"], wf["jobs"].keys()
steps = wf["jobs"]["labels"]["steps"]
assert len(steps) == 1 and "uses" not in steps[0], steps
step = steps[0]
assert step["env"] == {
    "GH_TOKEN": "${{ github.token }}",
    "NUMBER": "${{ github.event.pull_request.number }}",
    "ASSOCIATION": "${{ github.event.pull_request.author_association }}",
    "BODY": "${{ github.event.pull_request.body }}",
}, step["env"]
assert "${{" not in step["run"]
work.mkdir(parents=True, exist_ok=True)
script = work / "step.sh"
script.write_bytes(step["run"].encode())

budget = yaml.safe_load((wt / ".github/workflows/budget.yml").read_text(encoding="utf-8"))
size_run = next(s for s in budget["jobs"]["budget"]["steps"] if s.get("name") == "Size")["run"]
budget_script = work / "budget_size.sh"
budget_script.write_bytes(size_run.encode())

uncounted = subprocess.run(
    ["git", "-C", str(wt), "show", "HEAD:.github/uncounted-paths.txt"], capture_output=True, check=True
).stdout
kinds = [k["name"] for k in tomllib.loads((wt / "kinds.toml").read_text(encoding="utf-8"))["kind"]]
EXISTING = [
    "accessibility", "bug", "documentation", "duplicate", "enhancement", "finding", "good first issue",
    "help wanted", "invalid", "no-lint", "promote", "question", "rule-missed", "wontfix",
]
OURS = ["author:collaborator", "author:outside", "size:XS", "size:S", "size:M", "size:L", "size:over-400"]
OURS += [f"kind:{k}" for k in kinds]
ALL_LABELS = EXISTING + OURS


def pages(items, size=30):
    return [items[i : i + size] for i in range(0, len(items), size)] or [[]]


def write_pages(folder, items):
    folder.mkdir(parents=True)
    for i, page in enumerate(pages(items), 1):
        (folder / f"page{i}.json").write_text(json.dumps(page), encoding="utf-8")


def run_step(name, association, body, files, initial=(), repo_labels=ALL_LABELS):
    case = work / name
    if case.exists():
        shutil.rmtree(case)
    state, cwd = case / "state", case / "cwd"
    state.mkdir(parents=True)
    cwd.mkdir()
    (state / "number").write_text("4242")
    (state / "tip_sha").write_text(TIP)
    (state / "uncounted.txt").write_bytes(uncounted)
    write_pages(
        state / "files",
        [
            {"filename": f, "status": "modified", "additions": a, "deletions": d, "changes": a + d}
            for f, a, d in files
        ],
    )
    write_pages(state / "issue_labels", [{"name": n} for n in initial])
    (state / "issue_labels.names").write_text("".join(n + "\n" for n in initial), encoding="utf-8")
    write_pages(state / "repo_labels", [{"name": n} for n in repo_labels])
    (state / "calls.log").write_bytes(b"")
    (case / "ghconfig").mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GH_", "GITHUB_"))}
    env.update(
        PATH=str(fakegh) + os.pathsep + os.environ["PATH"],
        GITHUB_REPOSITORY=REPO,
        GITHUB_SHA=TIP,
        GH_TOKEN="not-a-token",
        GH_CONFIG_DIR=str(case / "ghconfig"),
        GH_PROMPT_DISABLED="1",
        NUMBER="4242",
        ASSOCIATION=association,
        BODY=body,
        FAKE_STATE=state.as_posix(),
        FAKE_JQ=jq,
        FAKE_JQ_FLAGS=jqflags,
    )
    p = subprocess.run(
        [bash, "--noprofile", "--norc", "-eo", "pipefail", "-x", str(script)],
        cwd=cwd,
        env=env,
        capture_output=True,
    )
    out, err = p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")
    records = [r.split("\x1f") for r in (state / "calls.log").read_text(encoding="utf-8").split("\x1e") if r]
    calls = [r[1:] for r in records if r[0] == "CALL"]
    adds = [r[1] for r in records if r[0] == "ADD"]
    deletes = [r[1] for r in records if r[0] == "DELETE"]
    refused = [r[1] for r in records if r[0] == "REFUSED"]
    counts = re.findall(r"^\++ lines=(\d+)\s*$", err, re.M)
    final = [n for n in initial if n not in deletes] + [a for a in adds if a not in initial]
    return {
        "rc": p.returncode,
        "out": out,
        "err": err,
        "calls": calls,
        "adds": adds,
        "deletes": deletes,
        "refused": refused,
        "lines": int(counts[-1]) if counts else None,
        "final": final,
        "cwd_left": sorted(os.listdir(cwd)),
        "warnings": [l for l in out.splitlines() if l.startswith("::warning::")],
    }


ALLOWED = [
    re.compile(rf"^api\x1f(repos/{REPO}/contents/\.github/uncounted-paths\.txt\?ref={TIP})\x1f-H\x1fAccept: application/vnd\.github\.raw$"),
    re.compile(rf"^api\x1frepos/{REPO}/pulls/4242/files\x1f--paginate\x1f--jq\x1f.+$"),
    re.compile(rf"^api\x1frepos/{REPO}/issues/4242/labels\x1f--paginate\x1f--jq\x1f\.\[\]\.name$"),
    re.compile(rf"^api\x1frepos/{REPO}/labels\x1f--paginate\x1f--jq\x1f\.\[\]\.name$"),
    re.compile(rf"^api\x1f-X\x1fDELETE\x1frepos/{REPO}/issues/4242/labels/(author|kind|size):[^\x1f]+\x1f--silent$"),
    re.compile(rf"^api\x1frepos/{REPO}/issues/4242/labels\x1f-f\x1flabels\[\]=(author|kind|size):[^\x1f]+\x1f--silent$"),
]

results = []


def check(name, r, final, adds=None, deletes=None, lines=None, warn=None, rc=0):
    problems = []
    if r["rc"] != rc:
        problems.append(f"exit {r['rc']} (want {rc}): {r['err'][-600:]}")
    if r["refused"]:
        problems.append(f"refused calls: {r['refused']}")
    for c in r["calls"]:
        joined = "\x1f".join(c)
        if not any(a.match(joined) for a in ALLOWED):
            problems.append(f"call outside the label API: {c}")
    if sorted(r["final"]) != sorted(final):
        problems.append(f"final {sorted(r['final'])} != {sorted(final)}")
    for a in r["adds"]:
        if a not in ALL_LABELS or a in r["deletes"]:
            problems.append(f"bad add {a}")
    if len(set(r["adds"])) != len(r["adds"]) or len(set(r["deletes"])) != len(r["deletes"]):
        problems.append("duplicate write")
    if adds is not None and sorted(r["adds"]) != sorted(adds):
        problems.append(f"adds {r['adds']} != {adds}")
    if deletes is not None and sorted(r["deletes"]) != sorted(deletes):
        problems.append(f"deletes {r['deletes']} != {deletes}")
    if lines is not None and r["lines"] != lines:
        problems.append(f"lines {r['lines']} != {lines}")
    if warn is not None and r["warnings"] != warn:
        problems.append(f"warnings {r['warnings']} != {warn}")
    if r["cwd_left"]:
        problems.append(f"files left in the empty working dir: {r['cwd_left']}")
    verdict = "PASS" if not problems else "FAIL"
    results.append((name, verdict))
    print(f"{verdict} {name}")
    print(f"     counted lines {r['lines']}; adds {r['adds']}; deletes {r['deletes']}; final {sorted(r['final'])}")
    if r["warnings"]:
        print(f"     warnings {r['warnings']}")
    print(f"     gh calls {len(r['calls'])}: " + "; ".join(" ".join(c[:3]) for c in r["calls"]))
    for p in problems:
        print(f"     problem: {p}")


# Card case 1: the owner, Kind: core, 5 lines.
r = run_step("c1-owner-core-5", "OWNER", "Kind: core\n\nA small change.\n", [("src/ritmelli/kernel/clock.py", 3, 2)])
check("card 1: owner, Kind: core, 5 lines", r, ["author:collaborator", "kind:core", "size:XS"],
      adds=["author:collaborator", "kind:core", "size:XS"], deletes=[], lines=5)

# Card case 2: outside, Kind: voice-effect, 120 counted lines (CRLF body, plus uv.lock that does not count).
r = run_step(
    "c2-outside-voice-120",
    "CONTRIBUTOR",
    "Kind: voice-effect\r\n\r\nA new voice effect.\r\n",
    [("src/ritmelli/features/voice/echo.py", 100, 0), ("src/ritmelli/features/voice/echo_test.py", 15, 5), ("uv.lock", 640, 210)],
)
check("card 2: outside, Kind: voice-effect, 120 lines", r, ["author:outside", "kind:voice-effect", "size:L"],
      adds=["author:outside", "kind:voice-effect", "size:L"], deletes=[], lines=120)

# Card case 3: outside, 1,500 lines over two pages of files; nothing closed nor commented.
big = [(f"src/ritmelli/features/sources/s{i:02}.py", 40, 3) for i in range(34)] + [("src/ritmelli/features/sources/last.py", 30, 8)]
assert sum(a + d for _, a, d in big) == 1500 and len(big) == 35
r = run_step("c3-outside-1500", "FIRST_TIME_CONTRIBUTOR", "Kind: source\n\nA big source.\n", big)
check("card 3: outside, 1,500 lines (35 files, 2 pages)", r, ["author:outside", "kind:source", "size:over-400"],
      adds=["author:outside", "kind:source", "size:over-400"], deletes=[], lines=1500)

# Card case 4: the body's Kind changes from core to tuning; the old kind label leaves, the rest stays.
r = run_step("c4-kind-change", "COLLABORATOR", "Kind: tuning\n\nNow a tuning.\n", [("src/ritmelli/a.py", 4, 1)],
             initial=["author:collaborator", "kind:core", "size:XS", "bug"])
check("card 4: Kind: core -> Kind: tuning in the body", r, ["author:collaborator", "kind:tuning", "size:XS", "bug"],
      adds=["kind:tuning"], deletes=["kind:core"], lines=5)

# Extra: no Kind on the first line (it is on the third); an old kind label leaves, no kind label comes.
r = run_step("x1-no-kind-line", "NONE", "Fix a typo.\n\nKind: core\n", [("README.md", 7, 5)], initial=["kind:core"])
check("extra: no Kind on line 1, old kind:core leaves", r, ["author:outside", "size:S"],
      adds=["author:outside", "size:S"], deletes=["kind:core"], lines=12)

r = run_step("x2-empty-body", "NONE", "", [("README.md", 1, 0)])
check("extra: empty body", r, ["author:outside", "size:XS"], lines=1)

r = run_step("x3-trailing-space", "OWNER", "Kind: core \n", [("README.md", 1, 0)])
check("extra: 'Kind: core ' (trailing space, Budget Plan also refuses it)", r, ["author:collaborator", "size:XS"], lines=1)

# Extra: a push and a new association move the size and author labels.
r = run_step("x4-author-size-move", "MEMBER", "Kind: port\n", [("src/ritmelli/x.py", 20, 10)],
             initial=["author:outside", "size:XS", "kind:port"])
check("extra: MEMBER now, 30 lines now", r, ["author:collaborator", "kind:port", "size:M"],
      adds=["author:collaborator", "size:M"], deletes=["author:outside", "size:XS"], lines=30)

# Extra: a kind that is not a label of the repo: warn, never create it.
r = run_step("x5-unknown-kind", "OWNER", "Kind: does-not-exist\n", [("README.md", 1, 0)])
check("extra: unknown kind only warns", r, ["author:collaborator", "size:XS"],
      adds=["author:collaborator", "size:XS"], warn=["::warning::kind:does-not-exist is not a label of this repo: create it"])

# Extra: before the labels exist in the repo, the step only warns and writes nothing.
r = run_step("x6-no-labels-yet", "OWNER", "Kind: core\n", [("README.md", 1, 0)], repo_labels=EXISTING)
check("extra: labels not created yet: no write", r, [], adds=[], deletes=[],
      warn=[f"::warning::{l} is not a label of this repo: create it" for l in ["author:collaborator", "kind:core", "size:XS"]])

# Extra: odd file names and a body that tries shell syntax; nothing runs, everything counts.
odd = [("src/a b.py", 1, 0), ("src/tab\there.py", 1, 0), ("src/new\nline.py", 1, 0), ("src/$(touch pwned).py", 1, 0),
       ("src/back\\slash.py", 1, 0), ("src/ação.py", 1, 0), ("src/`touch pwned2`.py", 1, 0), ("uv.lock\tx", 1, 0)]
r = run_step("x7-odd-names", "NONE", "Kind: `touch${IFS}pwned3`\n", odd)
check("extra: odd names and shell syntax in the body", r, ["author:outside", "size:XS"], lines=8,
      warn=["::warning::kind:`touch${IFS}pwned3` is not a label of this repo: create it"])

# Band edges.
for n, band in [(0, "XS"), (9, "XS"), (10, "S"), (29, "S"), (30, "M"), (99, "M"), (100, "L"), (400, "L"), (401, "over-400")]:
    files = [("src/ritmelli/x.py", n, 0)] if n else [("ui/src/pixel/sheets/a.png", 0, 0)]
    r = run_step(f"e{n}", "OWNER", "Kind: core\n", files)
    check(f"band edge {n} -> size:{band}", r, ["author:collaborator", "kind:core", f"size:{band}"], lines=n)


# Same count as the Budget's Size step, on a real git diff with every uncounted path and its near misses.
def git(repo, *args, **kw):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, **kw).stdout


repo = work / "git-repo"
if repo.exists():
    shutil.rmtree(repo)
repo.mkdir()
git(repo, "init", "-q", "-b", "main")
git(repo, "config", "core.autocrlf", "false")
(repo / ".github").mkdir()
(repo / ".github/uncounted-paths.txt").write_bytes(uncounted)
(repo / "README.md").write_text("base\n")
git(repo, "add", "-A")
git(repo, "-c", "user.name=proof", "-c", "user.email=proof@example.invalid", "commit", "-q", "-m", "base")
base_sha = git(repo, "rev-parse", "HEAD").decode().strip()
listed = [l for l in uncounted.decode().splitlines() if l]
targets = []
for i, path in enumerate(listed):
    if "." in Path(path).name:
        targets.append((path, 50 + i))
    else:
        targets.append((f"{path}/inside/x{i}.txt", 50 + i))
near = [
    ("uv.lock.old", 3), ("docs/uv.lock", 4), ("src/ritmelli/update/fixtures-extra/a.txt", 5),
    ("src/ritmelli/update/fixturesx", 6), ("filter/apo/micfx.cpp.bak", 7), ("ui/src/pixel/sheets2/a.txt", 8),
    ("filter/apo/voz.hpp", 9), ("src/ritmelli/storage/legacy/a.py", 10), ("filter/abi/describe.cpp", 11),
]
for path, n in targets + near:
    f = repo / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("".join(f"line {k}\n" for k in range(n)))
(repo / "README.md").write_text("head\nmore\n")
git(repo, "add", "-A")
git(repo, "-c", "user.name=proof", "-c", "user.email=proof@example.invalid", "commit", "-q", "-m", "head")
head_sha = git(repo, "rev-parse", "HEAD").decode().strip()
bp = subprocess.run(
    [bash, "--noprofile", "--norc", "-eo", "pipefail", "-x", str(budget_script)],
    cwd=repo, env={**os.environ, "BASE": base_sha, "HEAD": head_sha}, capture_output=True,
)
berr = bp.stderr.decode("utf-8", "replace")
bcount = int(re.findall(r"^\++ lines=(\d+)\s*$", berr, re.M)[-1])
numstat = git(repo, "diff", "--numstat", "--no-renames", "-z", f"{base_sha}...{head_sha}").decode()
api_files = []
for rec in [x for x in numstat.split("\0") if x]:
    a, d, path = rec.split("\t", 2)
    api_files.append((path, int(a), int(d)))
r = run_step("x8-same-as-budget", "OWNER", "Kind: core\n", api_files)
want = sum(n for _, n in near) + 3
print(f"     Budget Size step on the git diff: exit {bp.returncode}, {bcount} lines; labels step: {r['lines']}; by hand {want}")
check("extra: same count as the Budget Size step (every uncounted path + near misses)", r,
      ["author:collaborator", "kind:core", "size:M"], lines=bcount)
if bcount != want:
    results.append(("budget count by hand", "FAIL"))
    print(f"FAIL budget count {bcount} != {want}")

failed = [n for n, v in results if v != "PASS"]
print(f"\n{len(results) - len(failed)} of {len(results)} cases PASS")
sys.exit(1 if failed else 0)
