import io
import runpy
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from subprocess import CompletedProcess
from typing import Any

import pytest
from check_test import committed, git
from own_change import own_change

TOOL = Path(__file__).with_name("own_change.py")
CAUGHT = "elevator/caught/pr.json"


def history(root: Path) -> None:
    git(root, "init", "-q", "-b", "main")
    committed(root, {"a.py": "1\n2\n3\n4\n5\n6\n", "b.py": "b\n"})
    git(root, "switch", "-qc", "opened")
    committed(root, {"a.py": "1\n2\n3\n4\nfive\n5\n6\n", CAUGHT: "{}\n"})
    git(root, "switch", "-qc", "moved")
    committed(root, {"a.py": "1\n2\nfive\n3\n4\n5\n6\n"})
    git(root, "switch", "-q", "main")
    committed(root, {"b.py": "b\nb2\n"})
    git(root, "switch", "-qc", "merged", "opened")
    git(root, "merge", "-q", "--no-edit", "main")
    git(root, "switch", "-q", "main")
    committed(root, {"a.py": "1\n2\n3\nfour\n5\n6\n"})
    for name, line in (("indent", "  five"), ("both", "five")):
        git(root, "switch", "-qc", name, "merged")
        git(root, "merge", "-q", "-s", "ours", "--no-commit", "main")
        committed(root, {"a.py": f"1\n2\n3\nfour\n{line}\n5\n6\n"})
    git(root, "switch", "-qc", "caught")
    committed(root, {CAUGHT: "[]\n"})


@pytest.mark.timeout(10)
def test_a_merge_of_main_or_a_new_caught_file_keeps_the_id_and_a_changed_or_moved_line_does_not(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    history(tmp_path)
    monkeypatch.chdir(tmp_path)
    kept = {own_change("main", head) for head in ("opened", "merged", "both", "caught")}
    changed = [own_change("main", head) for head in ("indent", "moved")]
    assert (len(kept), [each in kept for each in changed]) == (1, [False, False])


@pytest.mark.timeout(10)
def test_it_prints_one_id_per_head_and_a_head_the_clone_lacks_as_it_is(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    git(tmp_path, "init", "-q", "-b", "main")
    committed(tmp_path, {"a.py": "a\n"})
    git(tmp_path, "switch", "-qc", "pr")
    committed(tmp_path, {"a.py": "b\n"})
    committed(tmp_path, {"a.py": "c\n"})
    real: Callable[..., Any] = subprocess.run

    def run(*args: Any, timeout: float, **kwargs: Any) -> CompletedProcess[bytes]:
        return real(*args, timeout=timeout, **kwargs)

    monkeypatch.setattr(subprocess, "run", run)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", [str(TOOL), "main"])
    monkeypatch.setattr(sys, "stdin", io.StringIO("pr\n\npr 1234567\n"))
    runpy.run_path(str(TOOL), run_name="__main__")
    printed = capsys.readouterr().out
    first = printed.split("\n")[0]
    assert (printed, len(first)) == (f"{first}\n{first}\n1234567\n", 80)
