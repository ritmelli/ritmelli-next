import subprocess
import sys
from pathlib import Path

import check
import pytest


def test_a_step_past_its_limit_is_killed_with_its_children_on_windows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    done: list[object] = []

    class Stalled:
        pid = 4321

        def __init__(self, command: list[str], **_: object) -> None:
            self.command = command

        def communicate(self, timeout: float) -> tuple[bytes, bytes]:
            done.append(timeout)
            raise subprocess.TimeoutExpired(self.command, timeout)

        def kill(self) -> None:
            done.append("kill")

        def wait(self) -> None:
            done.append("wait")

    def run(command: list[str], **given: object) -> None:
        done.append((command, given))

    monkeypatch.setattr(subprocess, "Popen", Stalled)
    monkeypatch.setattr(subprocess, "run", run)
    for platform in ("win32", "linux"):
        monkeypatch.setattr(sys, "platform", platform)
        with pytest.raises(subprocess.TimeoutExpired):
            check.ran(tmp_path, ["uv", "run", "pytest"], subprocess.STDOUT)
    tree = ["taskkill", "/T", "/F", "/PID", "4321"]
    killed = (tree, {"capture_output": True, "timeout": 60.0})
    assert done == [900.0, killed, "kill", "wait", 900.0, "kill", "wait"]
