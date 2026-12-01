import sys
from pathlib import Path

import mutate
import pytest

PYTEST_INI = Path(__file__).parents[2] / "pytest.ini"
SAME = "def same(a, b):\n    for equal in [a == b]:\n        return int(equal)\n"


def test_a_survivor_shows_before_a_run_stopped_at_the_next_mutant(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "pytest.ini").write_bytes(PYTEST_INI.read_bytes())
    (tmp_path / "same.py").write_text(SAME, "utf-8")
    passing: list[None] = [None, None]

    def failure(root: Path, tests: list[Path]) -> None:
        if not passing:
            raise TimeoutError
        return passing.pop()

    monkeypatch.setattr(mutate, "failure", failure)
    shown = tmp_path / "shown"
    with shown.open("w", encoding="utf-8") as out:
        monkeypatch.setattr(sys, "stdout", out)
        with pytest.raises(TimeoutError):
            mutate.survivors(tmp_path, "same.py", {2, 3}, set())
        assert shown.read_text("utf-8") == "same.py:2: same: a == b -> a != b\n"
