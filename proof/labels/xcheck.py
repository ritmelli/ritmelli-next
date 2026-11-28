"""Same count on real PR data: old Size step (main), new Size step (head), labels step with real read-only gh.

usage: xcheck.py <checkout of the head> <bare clone with refs/pull/*/head> <pulls.json> <work dir> <bash> <real gh> <head sha>
"""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

wt, bare, pulls, work, bash, real_gh, tip = (Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]),
                                             Path(sys.argv[4]), sys.argv[5], sys.argv[6], sys.argv[7])
rogh = Path(__file__).resolve().parent / "readonlygh"
work.mkdir(parents=True, exist_ok=True)


def step_of(text, job, name=None):
    wf = yaml.safe_load(text)
    steps = wf["jobs"][job]["steps"]
    return next(s for s in steps if name is None or s.get("name") == name)["run"]


old_size = step_of(subprocess.run(["git", "-C", str(bare), "show", "37caa46:.github/workflows/budget.yml"],
                                  capture_output=True, check=True).stdout.decode(), "budget", "Size")
new_size = step_of((wt / ".github/workflows/budget.yml").read_text(encoding="utf-8"), "budget", "Size")
labels = [s for s in yaml.safe_load((wt / ".github/workflows/labels.yml").read_text(encoding="utf-8"))["jobs"]["labels"]["steps"]][0]["run"]
for n, t in [("old_size.sh", old_size), ("new_size.sh", new_size), ("labels.sh", labels)]:
    (work / n).write_bytes(t.encode())
cwd = work / "cwd"
if cwd.exists():
    shutil.rmtree(cwd)
(cwd / ".github").mkdir(parents=True)
shutil.copyfile(wt / ".github/uncounted-paths.txt", cwd / ".github/uncounted-paths.txt")
lcwd = work / "labels-cwd"
lcwd.mkdir(exist_ok=True)

raw = pulls.read_text(encoding="utf-8")
dec, i, prs = json.JSONDecoder(), 0, []
while i < len(raw):
    while i < len(raw) and raw[i].isspace():
        i += 1
    if i >= len(raw):
        break
    obj, i = dec.raw_decode(raw, i)
    prs += obj
prs.sort(key=lambda p: p["number"])
LINES = re.compile(r"^\++ lines=(\d+)\s*$", re.M)


def count(script, env, cwd):
    p = subprocess.run([bash, "--noprofile", "--norc", "-eo", "pipefail", "-x", str(work / script)],
                       cwd=cwd, env=env, capture_output=True)
    err = p.stderr.decode("utf-8", "replace")
    found = LINES.findall(err)
    return p.returncode, int(found[-1]) if found else None, p.stdout.decode("utf-8", "replace"), err


def band(n):
    return "XS" if n < 10 else "S" if n < 30 else "M" if n < 100 else "L" if n <= 400 else "over-400"


log = work / "ro.log"
log.write_text("")
rows, bad = [], 0
for p in prs:
    num, base, head = p["number"], p["base"]["sha"], p["head"]["sha"]
    genv = {**os.environ, "GIT_DIR": str(bare), "BASE": base, "HEAD": head}
    o_rc, o_n, _, o_err = count("old_size.sh", genv, cwd)
    n_rc, n_n, _, n_err = count("new_size.sh", genv, cwd)
    lenv = {k: v for k, v in os.environ.items() if k == "GH_TOKEN" or not k.startswith(("GH_", "GITHUB_"))}
    lenv.update(PATH=str(rogh) + os.pathsep + os.environ["PATH"], REAL_GH=real_gh, RO_LOG=log.as_posix(),
                GITHUB_REPOSITORY="ritmelli/ritmelli-next", GITHUB_SHA=tip, NUMBER=str(num),
                ASSOCIATION=p["author_association"], BODY=p["body"] or "", GH_PROMPT_DISABLED="1")
    l_rc, l_n, l_out, l_err = count("labels.sh", lenv, lcwd)
    wanted = sorted(re.findall(r"^::warning::(\S+) is not a label of this repo", l_out, re.M))
    size = [w for w in wanted if w.startswith("size:")]
    ok = l_rc == 0 and o_n is not None and o_n == n_n == l_n and size == [f"size:{band(l_n)}"]
    bad += not ok
    rows.append(f"{'ok ' if ok else 'BAD'} #{num:<4} old {o_n} (rc {o_rc}) new {n_n} (rc {n_rc}) labels {l_n} (rc {l_rc}) -> {' '.join(wanted)}")
    print(rows[-1], flush=True)
    if not ok:
        print("   old err tail:", o_err[-300:].replace("\n", " | "))
        print("   labels err tail:", l_err[-500:].replace("\n", " | "))
reads = log.read_text().splitlines()
refused = [r for r in reads if r.startswith("REFUSED")]
print(f"\n{len(prs) - bad} of {len(prs)} PRs: old Size step = new Size step = labels step, size label in its band")
print(f"gh calls: {len(reads)} reads, {len(refused)} refused writes")
os.listdir(lcwd) and print("files left in the labels working dir:", os.listdir(lcwd))
sys.exit(1 if bad or refused or os.listdir(lcwd) else 0)
