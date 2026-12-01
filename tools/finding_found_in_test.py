from pathlib import Path

import finding
import pytest
from finding_test import FakeGh, record


@pytest.mark.parametrize(
    ("found_in", "shown"),
    [("round-2", "round 2"), ("proof", "proof"), ("final-review", "final review")],
)
def test_found_in_goes_in_the_marker_and_in_the_line(
    found_in: str, shown: str, tmp_path: Path
) -> None:
    gh = FakeGh()
    assert record(gh, tmp_path, **{"found-in": found_in}) == 0
    marker = f"<!-- occurrence pr=7 file=src/a.py line=3 kind=rule found={found_in} -->"
    line = f"Found in {shown} of #7 at `src/a.py:3` (rule):"
    assert f"{marker}\n{line}\n" in gh.issue["body"]


@pytest.mark.parametrize("found_in", ["writing", "round-0"])
def test_a_point_outside_the_cycle_exits_with_2(
    found_in: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    gh = FakeGh()
    with pytest.raises(SystemExit) as stop:
        record(gh, tmp_path, **{"found-in": found_in})
    assert stop.value.code == 2
    assert f"--found-in: {found_in!r} does not match" in capsys.readouterr().err
    assert not gh.issue


def test_without_found_in_the_issue_body_stays_as_it_was(tmp_path: Path) -> None:
    gh = FakeGh()
    record(gh, tmp_path)
    assert gh.issue["body"] == finding.INTRO + (
        "<!-- occurrence pr=7 file=src/a.py line=3 kind=rule -->\n"
        "Found in #7 at `src/a.py:3` (rule):\n\n"
        "```\n$ uv run ruff check --select E501\n"
        "src/a.py:3:89: E501 Line too long (91 > 88)\n```\n"
    )
