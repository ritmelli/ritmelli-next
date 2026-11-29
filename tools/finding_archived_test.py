from pathlib import Path

import finding
import pytest
from finding_test import ISSUES, FakeGh, record


def test_an_archived_finding_takes_the_occurrence_stays_closed_and_lists_last(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    gh = FakeGh()
    record(gh, tmp_path, name="dead-branch")
    gh.issue |= {"state": "closed", "reason": "not_planned"}
    record(gh, tmp_path, name="dead-branch", pr="8")
    assert "pr=8 " in gh.issue["comments"][0]["body"]
    assert gh.issue["state"] == "closed"
    assert gh.issue["labels"] == ["finding"]
    record(gh, tmp_path)
    capsys.readouterr()
    assert finding.main(["list"], gh) == 0
    assert capsys.readouterr().out == (
        f"long-line  1 PR  {ISSUES}/2\ndead-branch  2 PRs  archived  {ISSUES}/1\n"
    )
