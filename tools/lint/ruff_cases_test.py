import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CASES = Path(__file__).resolve().parent / "ruff"
CODES = sorted(path for path in CASES.glob("*") if path.is_dir())
OCCURRENCES = sorted(p for p in CASES.glob("*/*") if re.fullmatch(r"pr\d+\.py", p.name))
EVERY_CODE_APPLIES = "src/ritmelli/features"


@pytest.mark.parametrize("code", CODES, ids=lambda code: code.name)
def test_each_code_has_cases_from_two_prs(code: Path) -> None:
    cases = [case for case in OCCURRENCES if case.parent == code]
    assert len(cases) >= 2, f"{code.name}: one pr<n>.py per PR, from two PRs or more"


@pytest.mark.timeout(5)
@pytest.mark.parametrize("case", OCCURRENCES, ids=lambda p: f"{p.parent.name}-{p.stem}")
def test_ruff_flags_each_occurrence(case: Path) -> None:
    ruff = [sys.executable, "-m", "ruff", "check", "--ignore-noqa"]
    where = f"{EVERY_CODE_APPLIES}/{case.name}"
    flags = ["--output-format", "concise", "--stdin-filename", where]
    result = subprocess.run(
        [*ruff, *flags],
        input=case.read_text(encoding="utf-8"),
        cwd=ROOT,
        capture_output=True,
        encoding="utf-8",
    )
    code = case.parent.name
    flagged = [line for line in result.stdout.splitlines() if f": {code} " in line]
    assert flagged, result.stdout + result.stderr
