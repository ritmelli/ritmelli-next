import asyncio
import base64
import io
import json
import runpy
import shutil
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import pytest
import shot
from aiohttp import web
from aiohttp.test_utils import TestServer

TOOL = Path(__file__).with_name("shot.py")
PC = "http://127.0.0.1:1"
MOCK = f'import sys; print(\'{{"pc": "{PC}"}}\', flush=True); sys.stdin.read()'
UP = """import subprocess, sys, time
held = "import sys, time; f = open(sys.argv[1], 'w'); print(flush=True); time.sleep(0.3)"
profile = sys.argv[-1].removeprefix("--user-data-dir=") + "/held"
subprocess.Popen([sys.executable, "-c", held, profile], stdout=-1).stdout.readline()
sys.stderr.write("up\\nDevTools listening on ws://127.0.0.1:{}/x\\n")
time.sleep(30)"""
RESULTS = {
    "Target.createTarget": {"targetId": "t"},
    "Target.attachToTarget": {"sessionId": "s"},
    "Page.captureScreenshot": {"data": base64.b64encode(bytes(5 << 20)).decode()},
}
READY = shot.LATER.format(shot.called(shot.LOADED))
FITS = shot.called(shot.FITS)
STEPS = ["--click", "#deck .bar", "--type", "#search input=a=b", "--wait", "1500"]
SAID = """PASS browser
PASS ready
PASS --click #deck .bar
PASS --type #search input=a=b
PASS --wait 1500
PASS --expect #deck .title=Three
PASS --expect body[data-role=pc]
PASS fits 1366x768
"""

type Started = list[tuple[list[str], subprocess.Popen[Any]]]
type Asked = tuple[str, dict[str, Any], str | None]


def started(monkeypatch: pytest.MonkeyPatch, fake: str, chrome: str | None) -> Started:
    made: Started = []
    real = subprocess.Popen
    fakes = {sys.executable: MOCK, shot.EDGE: fake, "chrome": fake}

    def popen(command: list[str], **options: Any) -> subprocess.Popen[Any]:
        faked = [sys.executable, "-c", fakes[command[0]], *command[1:]]
        assert command[0] == sys.executable or options["stdout"] == subprocess.DEVNULL
        made.append((command, real(faked, **options)))
        return made[-1][1]

    monkeypatch.setattr(subprocess, "Popen", popen)
    monkeypatch.setattr(shutil, "which", {"google-chrome": chrome}.get)
    return made


def shoot(
    patch: pytest.MonkeyPatch,
    answers: Mapping[str, object],
    argv: list[str],
    chrome: str | None,
    shared: bool = False,
) -> tuple[int, Started, list[Asked]]:
    asked: list[Asked] = []

    async def devtools(request: web.Request) -> web.WebSocketResponse:
        socket = web.WebSocketResponse()
        await socket.prepare(request)
        async for message in socket:
            sent = json.loads(message.data)
            method, params = sent["method"], sent["params"]
            asked.append((method, params, sent.get("sessionId")))
            if (answer := answers.get(params.get("expression"))) is ...:
                continue
            value = answer() if callable(answer) else answer
            result = RESULTS.get(method, {"result": {"value": value}})
            await socket.send_json({"method": "Target.attachedToTarget"})
            await socket.send_json({"id": sent["id"], "result": result})
        return socket

    async def run() -> tuple[int, Started]:
        app = web.Application()
        app.router.add_get("/x", devtools)
        async with TestServer(app) as server:
            made = started(patch, UP.format(server.make_url("/x").port), chrome)
            given = ["--browser", str(server.make_url("/x"))] if shared else []
            return await shot.shoot(argv + given), made

    return *asyncio.run(run()), asked


def options(folder: Path, size: str) -> list[str]:
    seed, out = str(folder / "seed.json"), str(folder / "shot.png")
    return ["--seed", seed, "--role", "pc", "--size", size, "--out", out]


def evaluated(code: str) -> Asked:
    said = {"expression": code, "awaitPromise": True, "returnByValue": True}
    return "Runtime.evaluate", said, "s"


def pressed(kind: str) -> Asked:
    said = {"type": kind, "x": 100.5, "y": 20.0, "button": "left", "clickCount": 1}
    return "Input.dispatchMouseEvent", said, "s"


@pytest.mark.timeout(10)
def test_each_step_runs_in_its_order_and_a_page_that_fits_is_shot(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    pairs = [("#deck .title", "Three"), ("body[data-role=pc]", "")]
    seen = [shot.LATER.format(shot.called(shot.SEEN, *pair)) for pair in pairs]
    typed = f'({shot.FOCUSED})(...["#search input"])'
    center = shot.called(shot.CENTER, "#deck .bar")
    answers = dict.fromkeys([READY, typed, *seen], True) | {center: [100.5, 20.0]}
    flat = {FITS: {"width": 1367, "height": 769, "past": ""}}
    expects = ["--expect", "#deck .title=Three", "--expect", "body[data-role=pc]"]
    argv = options(tmp_path, "1366x768") + STEPS + expects
    code, made, asked = shoot(monkeypatch, answers | flat, argv, None)
    assert (code, capsys.readouterr().out) == (0, SAID)
    assert (tmp_path / "shot.png").read_bytes() == bytes(5 << 20)
    metrics = {"width": 1366, "height": 768, "deviceScaleFactor": 1, "mobile": False}
    assert asked == [
        ("Target.createTarget", {"url": "about:blank"}, None),
        ("Target.attachToTarget", {"targetId": "t", "flatten": True}, None),
        ("Emulation.setDeviceMetricsOverride", metrics, "s"),
        ("Page.navigate", {"url": PC + shot.PAGE}, "s"),
        *map(evaluated, [READY, center]),
        *map(pressed, ["mousePressed", "mouseReleased"]),
        evaluated(typed),
        ("Input.insertText", {"text": "a=b"}, "s"),
        evaluated("new Promise((done) => setTimeout(done, 1500))"),
        *map(evaluated, [*seen, FITS]),
        ("Page.captureScreenshot", {"format": "png"}, "s"),
    ]
    (mock, first), (browser, _) = made
    flags = "--headless=new --remote-debugging-port=0 --lang=en-US --hide-scrollbars"
    assert mock == [sys.executable, "-m", "ritmelli.app", "--mock", "--seed", argv[1]]
    assert browser[:-1] == [shot.EDGE, *flags.split(), "about:blank"]
    profile = Path(browser[-1].removeprefix("--user-data-dir="))
    assert (first.stdin is not None, profile.exists()) == (True, False)


@pytest.mark.timeout(10)
def test_a_step_that_finds_nothing_and_a_page_wider_than_the_screen_fail(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    clock = iter([0.0, 0.0, 0.0, 4.9, 5.0])
    monkeypatch.setattr(shot, "time", SimpleNamespace(monotonic=clock.__next__))
    cast(io.TextIOWrapper, sys.stdout).reconfigure(encoding="cp1252")
    wide = {FITS: {"width": 3000, "height": 844, "past": "body"}}
    steps = ["--click", "#gone", "--type", "#gone=曲", "--expect", "#gone"]
    argv = options(tmp_path, "390x844") + steps
    code, made, asked = shoot(monkeypatch, {READY: True} | wide, argv, "chrome")
    said = "FAIL --click #gone\nFAIL --type #gone=曲\nFAIL --expect #gone\n"
    fits = "FAIL fits 390x844: body goes past the screen\n"
    assert capsys.readouterr().out == f"PASS browser\nPASS ready\n{said}{fits}"
    sent = [method for method, _, _ in asked if method.startswith("Input.")]
    assert (code, [c[0] for c, _ in made], sent) == (1, [sys.executable, "chrome"], [])


@pytest.mark.timeout(10)
def test_a_page_that_never_gets_ready_is_not_shot_and_both_processes_end(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    clock = iter([0.0, 9.9, 10.0])
    monkeypatch.setattr(shot, "time", SimpleNamespace(monotonic=clock.__next__))
    code, made, asked = shoot(monkeypatch, {READY: ...}, options(tmp_path, "1x1"), None)
    assert (code, capsys.readouterr().out) == (1, "PASS browser\nFAIL ready\n")
    assert (asked[-1], (tmp_path / "shot.png").exists()) == (evaluated(READY), False)
    assert [each.returncode != 0 for _, each in made] == [False, True]


@pytest.mark.timeout(5)
def test_a_browser_that_exits_before_its_address_ends_the_mock_and_exits_with_1(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    made = started(monkeypatch, "pass", None)
    monkeypatch.setattr(sys, "argv", [str(TOOL), *options(tmp_path, "1366x768")])
    with pytest.raises(SystemExit) as done:
        runpy.run_path(str(TOOL), run_name="__main__")
    assert (done.value.code, capsys.readouterr().out) == (1, "FAIL browser\n")
    assert (made[0][1].returncode, (tmp_path / "shot.png").exists()) == (0, False)


def test_a_page_that_scrolls_down_fits_only_below_the_desk_width() -> None:
    page = {"width": 900, "height": 602, "past": "main"}
    wide = page | {"width": 901, "height": 600}
    ok = [shot.fit(page, 900, 600), shot.fit(page, 899, 600), shot.fit(wide, 899, 600)]
    assert ok == [False, True, False]
