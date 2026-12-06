import hashlib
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
START = {"a.py": "x = 1\n", "b.py": "import a\nimport h\n", "c.py": "clips = 1\n"}
IMPORTS = "import a\nimport c\nimport e\nimport g\nimport h\n"
SORTED = "import a\nimport c\nimport d\nimport e\nimport g\nimport h\n"
LOST = b"lost\n"
MERGES: tuple[tuple[str, dict[str, str]], ...] = (
    ("resolved", {}),
    ("outside", {"c.py": "gone = 1\n"}),
    ("added", {"b.py": SORTED + "new = 2\n"}),
    ("binary", {"e.bin": "\0"}),
    ("unreadable", {"u.py": LOST.decode()}),
)


def history(root: Path) -> None:
    git(root, "init", "-q", "-b", "main")
    committed(root, START)
    git(root, "switch", "-qc", "side")
    committed(root, {"f.py": "f\n"})
    git(root, "switch", "-qc", "opened", "main")
    committed(root, {"a.py": "x = 2\n", "b.py": IMPORTS, CAUGHT: "{}\n"})
    git(root, "switch", "-q", "main")
    committed(root, {"d.py": "d\n"})
    git(root, "switch", "-qc", "merged", "opened")
    git(root, "merge", "-q", "--no-edit", "main")
    git(root, "switch", "-qc", "branch")
    git(root, "merge", "-q", "--no-edit", "side")
    git(root, "switch", "-q", "main")
    committed(root, {"a.py": "x = 1 + y\n", "b.py": "import a\nimport d\nimport h\n"})
    for name, files in MERGES:
        git(root, "switch", "-qc", name, "merged")
        git(root, "merge", "-q", "-s", "ours", "--no-commit", "main")
        committed(root, {"a.py": "x = 2 + y\n", "b.py": SORTED} | files)
    git(root, "switch", "-qc", "caught", "resolved")
    committed(root, {CAUGHT: "[]\n"})
    git(root, "switch", "-qc", "changed")
    committed(root, {"a.py": "x = 3 + y\n"})
    blob = hashlib.sha1(b"blob %d\0%b" % (len(LOST), LOST)).hexdigest()
    lost = root / ".git" / "objects" / blob[:2] / blob[2:]
    lost.chmod(0o644)
    lost.unlink()


@pytest.mark.timeout(10)
def test_a_merge_of_main_keeps_the_id_through_its_conflicts_and_a_change_outside_them_does_not(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    history(tmp_path)
    monkeypatch.chdir(tmp_path)
    same = ("opened", "merged", "resolved", "caught")
    kept = {own_change("main", head) for head in same}
    other = ("outside", "added", "binary", "unreadable", "branch", "changed")
    changed = [own_change("main", head) in kept for head in other]
    assert (len(kept), changed) == (1, [False] * 6)


@pytest.mark.timeout(10)
def test_it_prints_one_id_per_head_and_a_head_the_clone_lacks_or_the_base_holds_as_it_is(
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
    monkeypatch.setattr(sys, "stdin", io.StringIO("pr\n\npr 1234567 main\n"))
    runpy.run_path(str(TOOL), run_name="__main__")
    printed = capsys.readouterr().out
    first = printed.split("\n")[0]
    assert (printed, len(first)) == (f"{first}\n{first}\n1234567\nmain\n", 40)
