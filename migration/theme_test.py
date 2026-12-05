import io
import os
import runpy
import subprocess
import sys
from pathlib import Path
from typing import Any, cast

import pytest
import theme

SHOT = str(Path(__file__).parents[1] / "tools" / "shot.py")
OPEN = [sys.executable, "-u", SHOT, "--open"]
ADDRESS = "ws://127.0.0.1:9/x"
BROWSER = {"stdin": subprocess.PIPE, "stdout": subprocess.PIPE, "encoding": "utf-8"}
OPTIONS = {
    "stdout": subprocess.PIPE,
    "stderr": subprocess.STDOUT,
    "encoding": "utf-8",
    "errors": "replace",
}
KILLED = {"capture_output": True, "timeout": 300.0}
TEMP = ("TMP", "TEMP", "TMPDIR")
LIST = """seed = '{"note": "Café"}'
role = "pc"
size = "1366x768"

[line.shown]
steps = ["--expect", "#deck .title=Three"]
[line.gone]
role = "phone"
size = "390x844 1024x600"
fails = "#1"
"failing 1024x600" = ["--click #gone 曲"]
steps = ["--click", "#gone"]
[line.slow]
fails = "#4"
"failing 1366x768" = ["--click #gone 曲"]
steps = ["--click", "#slow"]
[line.later]
waits = "the devices dialog, #2"
[line.elsewhere]
out = "the pixel art"
[line.noted]
fails = "#3"
"""
SAID = """PASS shown 1366x768
FAIL gone 390x844
  PASS ready
  FAIL --click #gone 曲
FAIL gone 1024x600 #1
  PASS ready
  FAIL --click #gone 曲
FAIL slow 1366x768
  PASS ready
  FAIL timed out
WAITS later the devices dialog, #2
OUT elsewhere the pixel art
FAIL noted #3
"""

type Ran = list[tuple[list[str], dict[str, Any], str]]


@pytest.fixture
def ran(monkeypatch: pytest.MonkeyPatch) -> Ran:
    calls: Ran = []

    class Shot:
        pid = 4321

        def __init__(self, command: list[str], **options: Any) -> None:
            seed = ""
            if command != OPEN:
                seed = Path(command[command.index("--seed") + 1]).read_text("utf-8")
            calls.append((command, options, seed))
            Path(options["env"]["TMP"], "profile").mkdir()
            self.held = Path(options["env"]["TMP"], "held").open("w")
            self.stdout = io.StringIO(f"{ADDRESS}\n")
            self.command = command
            opened = sum(each == OPEN for each, _, _ in calls)
            self.lost = "#lost" in command and opened == 1
            self.returncode = int("#gone" in command or "#slow" in command or self.lost)

        def communicate(self, timeout: float | None = None) -> tuple[str, None]:
            if "#slow" in self.command and timeout:
                raise subprocess.TimeoutExpired(self.command, timeout)
            if self.command == OPEN:
                calls.append((["ended"], {"timeout": timeout}, ""))
            if self.lost:
                return "FAIL browser\n", None
            gone = "FAIL --click #gone 曲\n" if "#gone" in self.command else ""
            return f"PASS ready\n{gone}", None

    def run(command: list[str], **options: Any) -> None:
        calls.append((command, options, ""))

    monkeypatch.setattr(subprocess, "Popen", Shot)
    monkeypatch.setattr(subprocess, "run", run)
    return calls


def shot(folder: Path, name: str, role: str, size: str, *steps: str) -> list[str]:
    seed, picture = str(folder / f"{name}.json"), str(folder / f"{name}-{size}.png")
    options = ["--seed", seed, "--role", role, "--size", size, "--out", picture]
    return [sys.executable, "-u", SHOT, *options, "--browser", ADDRESS, *steps]


def test_a_line_that_fails_shows_its_steps_and_one_that_waits_or_is_out_is_no_pass(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    ran: Ran,
) -> None:
    (tmp_path / "theme.toml").write_text(LIST, "utf-8")
    monkeypatch.setattr(theme, "LIST", tmp_path / "theme.toml")
    cast(io.TextIOWrapper, sys.stdout).reconfigure(encoding="cp1252")
    folder = tmp_path / "shots" / "new"
    assert (theme.main(folder), capsys.readouterr().out) == (1, SAID)
    assert [command for command, _, _ in ran] == [
        OPEN,
        shot(folder, "shown", "pc", "1366x768", "--expect", "#deck .title=Three"),
        shot(folder, "gone", "phone", "390x844", "--click", "#gone"),
        shot(folder, "gone", "phone", "1024x600", "--click", "#gone"),
        shot(folder, "slow", "pc", "1366x768", "--click", "#slow"),
        ["taskkill", "/T", "/F", "/PID", "4321"],
        ["ended"],
    ]
    temps = [options.pop("env") for _, options, _ in ran[:5]]
    shots = [(OPTIONS, '{"note": "Café"}')] * 4 + [(KILLED, "")]
    asked = [(BROWSER, ""), *shots, ({"timeout": 300.0}, "")]
    assert [(options, seed) for _, options, seed in ran] == asked
    assert temps == [os.environ | dict.fromkeys(TEMP, env["TMP"]) for env in temps]
    assert {Path(env["TMP"]).parent for env in temps} == {folder}
    assert not any(Path(env["TMP"], "profile").exists() for env in temps)


def test_a_list_that_only_passes_waits_or_is_out_ends_with_0_past_a_lost_browser(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    ran: Ran,
) -> None:
    later = '[line.lost]\nsteps = ["--click", "#lost"]\n[line.later]\nwaits = "#2"\n'
    (tmp_path / "theme.toml").write_text(LIST.split("[line.gone]")[0] + later, "utf-8")
    monkeypatch.setattr(theme, "LIST", tmp_path / "theme.toml")
    said = "PASS shown 1366x768\nPASS lost 1366x768\nWAITS later #2\n"
    assert (theme.main(tmp_path), capsys.readouterr().out) == (0, said)
    lost = ["--open", "#deck .title=Three", "#lost", "ended", "--open", "#lost"]
    assert [command[-1] for command, _, _ in ran] == [*lost, "ended"]


def test_the_list_of_v070_runs_through_the_shot_tool_into_the_given_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, ran: Ran
) -> None:
    monkeypatch.setattr(sys, "argv", ["theme.py", str(tmp_path)])
    with pytest.raises(SystemExit) as ended:
        runpy.run_path(str(Path(__file__).with_name("theme.py")), run_name="__main__")
    assert ended.value.code == 1
    shots = {(command[2], Path(command[4]).parent) for command, _, _ in ran[1:-1]}
    assert shots == {(SHOT, tmp_path)}
