from pathlib import Path
from subprocess import CompletedProcess

import check
import pytest
from check_test import committed, forked, git


@pytest.mark.timeout(20)
def test_an_open_merge_stops_the_run_before_any_step_and_its_commit_lets_it_go_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    forked(tmp_path, "      - run: uv run pytest\n")
    git(tmp_path, "checkout", "-q", "-b", "main")
    committed(tmp_path, {"b.py": "main\n"})
    git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(tmp_path, "checkout", "-q", "feature/x")
    committed(tmp_path, {"a.py": "pr\n"})
    git(tmp_path, "merge", "-q", "--no-commit", "origin/main")
    steps: list[list[str]] = []

    def echoed(_: Path, command: list[str]) -> CompletedProcess[bytes]:
        steps.append(command)
        return CompletedProcess(command, 0, b"")

    monkeypatch.setattr(check, "echoed", echoed)
    stopped = (check.main(tmp_path), capsys.readouterr().out, steps)
    assert stopped == (1, f"{check.MERGING}\n", [])
    git(tmp_path, "commit", "-q", "--no-edit")
    assert check.main(tmp_path) == 0
