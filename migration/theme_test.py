import io
import runpy
import subprocess
import sys
from pathlib import Path
from typing import Any, cast

import pytest
import theme

SHOT = str(Path(__file__).parents[1] / "tools" / "shot.py")
OPTIONS = {
    "stdout": subprocess.PIPE,
    "stderr": subprocess.STDOUT,
    "encoding": "utf-8",
    "timeout": 300.0,
}
LIST = """seed = '{"note": "Café"}'
role = "pc"
size = "1366x768"

[line.shown]
steps = ["--expect", "#deck .title=Three"]
[line.gone]
role = "phone"
size = "390x844 1024x600"
steps = ["--click", "#gone"]
[line.known]
fails = "#1"
steps = ["--click", "#gone"]
[line.later]
waits = "the devices dialog, #2"
[line.elsewhere]
out = "the pixel art"
[line.noted]
fails = "#3"
"""
SAID = """PASS shown 1366x768
FAIL gone 390x844
  FAIL --click #gone 曲
FAIL gone 1024x600
  FAIL --click #gone 曲
FAIL known 1366x768 #1
  FAIL --click #gone 曲
WAITS later the devices dialog, #2
OUT elsewhere the pixel art
FAIL noted #3
"""

type Ran = list[tuple[list[str], dict[str, Any], str]]


@pytest.fixture
def ran(monkeypatch: pytest.MonkeyPatch) -> Ran:
    calls: Ran = []

    def run(command: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        seed = Path(command[command.index("--seed") + 1]).read_text("utf-8")
        calls.append((command, options, seed))
        gone = "#gone" in command
        said = "FAIL --click #gone 曲\n" if gone else "PASS ready\n"
        return subprocess.CompletedProcess(command, int(gone), said)

    monkeypatch.setattr(subprocess, "run", run)
    return calls


def listed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, text: str) -> None:
    (tmp_path / "theme.toml").write_text(text, "utf-8")
    monkeypatch.setattr(theme, "LIST", tmp_path / "theme.toml")


def shot(folder: Path, name: str, role: str, size: str, *steps: str) -> list[str]:
    seed, picture = str(folder / f"{name}.json"), str(folder / f"{name}-{size}.png")
    options = ["--seed", seed, "--role", role, "--size", size, "--out", picture]
    return [sys.executable, SHOT, *options, *steps]


def test_a_line_that_fails_shows_its_steps_and_one_that_waits_or_is_out_is_no_pass(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    ran: Ran,
) -> None:
    listed(tmp_path, monkeypatch, LIST)
    cast(io.TextIOWrapper, sys.stdout).reconfigure(encoding="cp1252")
    folder = tmp_path / "shots" / "new"
    assert (theme.main(folder), capsys.readouterr().out) == (1, SAID)
    assert [command for command, _, _ in ran] == [
        shot(folder, "shown", "pc", "1366x768", "--expect", "#deck .title=Three"),
        shot(folder, "gone", "phone", "390x844", "--click", "#gone"),
        shot(folder, "gone", "phone", "1024x600", "--click", "#gone"),
        shot(folder, "known", "pc", "1366x768", "--click", "#gone"),
    ]
    assert [(options, seed) for _, options, seed in ran] == [
        (OPTIONS, '{"note": "Café"}')
    ] * 4


def test_a_list_that_only_passes_waits_or_is_out_ends_with_0(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    ran: Ran,
) -> None:
    later = '[line.later]\nwaits = "#2"\n'
    listed(tmp_path, monkeypatch, LIST.split("[line.gone]")[0] + later)
    assert (theme.main(tmp_path), capsys.readouterr().out) == (
        0,
        "PASS shown 1366x768\nWAITS later #2\n",
    )
    assert len(ran) == 1


def test_the_list_of_v070_gives_each_line_a_verdict_through_the_shot_tool(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    ran: Ran,
) -> None:
    monkeypatch.setattr(sys, "argv", ["theme.py", str(tmp_path)])
    with pytest.raises(SystemExit) as ended:
        runpy.run_path(str(Path(__file__).with_name("theme.py")), run_name="__main__")
    said = {line.split()[0] for line in capsys.readouterr().out.splitlines()}
    assert (ended.value.code, said) == (1, {"PASS", "FAIL", "WAITS", "OUT"})
    shots = {(command[1], Path(command[3]).parent) for command, _, _ in ran}
    assert shots == {(SHOT, tmp_path)}
