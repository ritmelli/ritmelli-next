import runpy
import shutil
import subprocess
from pathlib import Path

import pytest

import ritmelli.features
from ritmelli.kernel.command import discover
from ritmelli.kernel.contract import contract
from ritmelli.transports import contract as mode

TOOL = Path(__file__).with_name("ui.py")
NPM = "npm-on-the-path"
Ran = list[tuple[list[str], Path, float]]


def faked(monkeypatch: pytest.MonkeyPatch, npm: str | None, failing: str) -> Ran:
    ran: Ran = []

    def run(
        command: list[str], cwd: Path, timeout: float
    ) -> subprocess.CompletedProcess[bytes]:
        ran.append((command, cwd, timeout))
        return subprocess.CompletedProcess(command, int(command[-1] == failing))

    def which(_: str) -> str | None:
        return npm

    monkeypatch.setattr(subprocess, "run", run)
    monkeypatch.setattr(shutil, "which", which)
    return ran


def test_the_step_writes_the_types_then_runs_ci_types_and_lint_in_ui(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "ui" / "src").mkdir(parents=True)
    ran = faked(monkeypatch, NPM, "")
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit) as done:
        runpy.run_path(str(TOOL), run_name="__main__")
    steps = [[NPM, "ci"], [NPM, "run", "types"], [NPM, "run", "lint"]]
    assert (done.value.code, ran) == (0, [(s, tmp_path / "ui", 120.0) for s in steps])
    written = (tmp_path / "ui" / "src" / "contract.d.ts").read_text("utf-8")
    assert written == mode.typescript(contract(discover(ritmelli.features)))


def test_the_first_step_that_fails_stops_the_others(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "ui" / "src").mkdir(parents=True)
    ran = faked(monkeypatch, NPM, "types")
    assert runpy.run_path(str(TOOL))["main"](tmp_path) == 1
    assert [command for command, _, _ in ran] == [[NPM, "ci"], [NPM, "run", "types"]]


def test_without_npm_the_step_fails_and_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "ui" / "src").mkdir(parents=True)
    ran = faked(monkeypatch, None, "")
    tool = runpy.run_path(str(TOOL))
    said = f"{tool['NO_NPM']}\n"
    assert (tool["main"](tmp_path), capsys.readouterr().out, ran) == (1, said, [])


def test_types_that_fail_stop_the_step_before_npm(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ran = faked(monkeypatch, NPM, "")

    def refused(_: list[str], /) -> int:
        return 1

    monkeypatch.setattr(mode, "main", refused)
    assert (runpy.run_path(str(TOOL))["main"](tmp_path), ran) == (1, [])
