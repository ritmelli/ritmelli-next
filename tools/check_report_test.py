import json
import subprocess
from pathlib import Path
from subprocess import CompletedProcess

import check
import pytest
from check_test import git, planted


@pytest.mark.timeout(5)
def test_a_tool_that_stops_without_a_report_is_noted_as_its_step_and_the_run_goes_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git(tmp_path, "init", "-q", "-b", "feature/x")
    steps = "- run: uv run ruff check --ignore-noqa\n- run: uv run pyright\n"
    planted(tmp_path, {".github/workflows/check.yml": steps})

    def ran(
        _: Path, command: list[str], stderr: int = subprocess.STDOUT
    ) -> CompletedProcess[bytes]:
        return CompletedProcess(command, 2, b"")

    monkeypatch.setattr(check, "ran", ran)
    monkeypatch.setattr(check, "echoed", ran)
    assert check.main(tmp_path) == 1
    lines = (tmp_path / ".git" / check.RECORD).read_text("utf-8").splitlines()
    rows = [json.loads(line) for line in lines]
    assert [(r["tool"], r["rule"], r["file"]) for r in rows] == [
        ("ruff check", "uv run ruff check --ignore-noqa", ""),
        ("pyright", "uv run pyright", ""),
    ]
