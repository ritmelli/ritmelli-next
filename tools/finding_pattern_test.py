from pathlib import Path

import pytest
from finding_test import FakeGh, record


@pytest.mark.parametrize(
    "name", ["scenario-passes-without-the-rule", "overstated-claim-in-pr-body"]
)
def test_a_pattern_under_a_name_review_md_lists_exits_with_2(
    name: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    gh = FakeGh()
    with pytest.raises(SystemExit) as stop:
        record(gh, tmp_path, name=name, kind="pattern")
    assert stop.value.code == 2
    listed = f"REVIEW.md lists {name}, and a listed item is a finding of the PR"
    assert f"--kind pattern: {listed}\n" in capsys.readouterr().err
    assert not gh.issue


@pytest.mark.parametrize("kind", ["bug", "leftover", "pattern"])
def test_each_kind_under_a_name_review_md_does_not_list_is_recorded(
    kind: str, tmp_path: Path
) -> None:
    gh = FakeGh()
    marker = f"<!-- occurrence pr=7 file=src/a.py line=3 kind={kind} -->"
    assert record(gh, tmp_path, kind=kind) == 0
    assert marker in gh.issue["body"]


def test_a_rule_under_a_name_review_md_lists_is_recorded(tmp_path: Path) -> None:
    gh = FakeGh()
    assert record(gh, tmp_path, name="scenario-passes-without-the-rule") == 0
    assert gh.issue["title"] == "finding: scenario-passes-without-the-rule"
