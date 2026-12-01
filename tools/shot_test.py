import asyncio
import base64
import json
import runpy
import shutil
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
import shot
from aiohttp import web
from aiohttp.test_utils import TestServer

TOOL = Path(__file__).with_name("shot.py")
PC = "http://127.0.0.1:1"
MOCK = f'import sys; print(\'{{"pc": "{PC}"}}\', flush=True); sys.stdin.read()'
UP = "import sys; sys.stderr.write('up\\nDevTools listening on ws://127.0.0.1:{}/x\\n')"
RESULTS = {
    "Target.createTarget": {"targetId": "t"},
    "Target.attachToTarget": {"sessionId": "s"},
    "Page.captureScreenshot": {"data": base64.b64encode(b"png").decode()},
}
READY = shot.LATER.format(shot.called(shot.LOADED))
FITS = shot.called(shot.FITS)
STEPS = ["--click", "#deck .bar", "--type", "#search input=a=b"]
SAID = """PASS browser
PASS ready
PASS --click #deck .bar
PASS --type #search input=a=b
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
        options.setdefault("stdin", subprocess.PIPE)
        faked = [sys.executable, "-c", fakes[command[0]], *command[1:]]
        made.append((command, real(faked, **options)))
        return made[-1][1]

    def which(_: str) -> str | None:
        return chrome

    monkeypatch.setattr(subprocess, "Popen", popen)
    monkeypatch.setattr(shutil, "which", which)
    return made


def shoot(
    patch: pytest.MonkeyPatch,
    answers: Mapping[str, object],
    argv: list[str],
    chrome: str | None,
) -> tuple[int, Started, list[Asked]]:
    asked: list[Asked] = []

    async def devtools(request: web.Request) -> web.WebSocketResponse:
        socket = web.WebSocketResponse()
        await socket.prepare(request)
        async for message in socket:
            sent = json.loads(message.data)
            method, params = sent["method"], sent["params"]
            asked.append((method, params, sent.get("sessionId")))
            value = {"result": {"value": answers.get(params.get("expression"))}}
            result = value if method == "Runtime.evaluate" else RESULTS.get(method, {})
            await socket.send_json({"method": "Target.attachedToTarget"})
            await socket.send_json({"id": sent["id"], "result": result})
        return socket

    async def run() -> tuple[int, Started]:
        app = web.Application()
        app.router.add_get("/x", devtools)
        async with TestServer(app) as server:
            up = UP.format(server.make_url("/x").port) + "; sys.stdin.read()"
            made = started(patch, up, chrome)
            return await shot.shoot(argv), made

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


def test_each_step_runs_in_its_order_and_a_page_that_fits_is_shot(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    pairs = [("#deck .title", "Three"), ("body[data-role=pc]", "")]
    seen = [shot.LATER.format(shot.called(shot.SEEN, *pair)) for pair in pairs]
    typed = shot.called(shot.TYPED, "#search input", "a=b")
    center = shot.called(shot.CENTER, "#deck .bar")
    answers = dict.fromkeys([READY, typed, *seen], True) | {center: [100.5, 20.0]}
    flat = {FITS: {"sideways": False, "down": False, "past": ""}}
    expects = ["--expect", "#deck .title=Three", "--expect", "body[data-role=pc]"]
    argv = options(tmp_path, "1366x768") + STEPS + expects
    code, made, asked = shoot(monkeypatch, answers | flat, argv, None)
    assert (code, capsys.readouterr().out) == (0, SAID)
    assert (tmp_path / "shot.png").read_bytes() == b"png"
    metrics = {"width": 1366, "height": 768, "deviceScaleFactor": 1, "mobile": False}
    assert asked == [
        ("Target.createTarget", {"url": "about:blank"}, None),
        ("Target.attachToTarget", {"targetId": "t", "flatten": True}, None),
        ("Emulation.setDeviceMetricsOverride", metrics, "s"),
        ("Page.navigate", {"url": PC + shot.PAGE}, "s"),
        *map(evaluated, [READY, center]),
        *map(pressed, ["mousePressed", "mouseReleased"]),
        *map(evaluated, [typed, *seen, FITS]),
        ("Page.captureScreenshot", {"format": "png"}, "s"),
    ]
    (mock, first), (browser, second) = made
    flags = "--headless=new --remote-debugging-port=0 --lang=en-US --hide-scrollbars"
    assert mock == [sys.executable, "-m", "ritmelli.app", "--mock", "--seed", argv[1]]
    assert browser[:-1] == [shot.EDGE, *flags.split()]
    profile = Path(browser[-1].removeprefix("--user-data-dir="))
    assert (first.returncode, second.returncode != 0) == (0, True)
    assert not profile.exists()


def test_a_step_that_finds_nothing_and_a_page_wider_than_the_screen_fail(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    clock = iter([0.0, 0.0, 0.0, 4.9, 5.0])
    monkeypatch.setattr(shot, "time", SimpleNamespace(monotonic=clock.__next__))
    wide = {FITS: {"sideways": True, "down": False, "past": "body"}}
    steps = ["--click", "#gone", "--type", "#gone=x", "--expect", "#gone"]
    argv = options(tmp_path, "390x844") + steps
    code, made, _ = shoot(monkeypatch, {READY: True} | wide, argv, "chrome")
    said = "FAIL --click #gone\nFAIL --type #gone=x\nFAIL --expect #gone\n"
    fits = "FAIL fits 390x844: body goes past the screen\n"
    assert capsys.readouterr().out == f"PASS browser\nPASS ready\n{said}{fits}"
    assert (code, [command[0] for command, _ in made]) == (
        1,
        [sys.executable, "chrome"],
    )


def test_a_page_that_never_gets_ready_is_not_shot_and_both_processes_end(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    clock = iter([0.0, 9.9, 10.0])
    monkeypatch.setattr(shot, "time", SimpleNamespace(monotonic=clock.__next__))
    code, made, asked = shoot(monkeypatch, {}, options(tmp_path, "1366x768"), None)
    assert (code, capsys.readouterr().out) == (1, "PASS browser\nFAIL ready\n")
    assert (asked[-1], (tmp_path / "shot.png").exists()) == (evaluated(READY), False)
    assert [each.returncode != 0 for _, each in made] == [False, True]


def test_a_browser_that_exits_before_its_address_ends_the_mock_and_exits_with_1(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    made = started(monkeypatch, "pass", None)
    monkeypatch.setattr(sys, "argv", [str(TOOL), *options(tmp_path, "1366x768")])
    with pytest.raises(SystemExit) as done:
        runpy.run_path(str(TOOL), run_name="__main__")
    assert (done.value.code, capsys.readouterr().out) == (1, "FAIL browser\n")
    assert (made[0][1].returncode, (tmp_path / "shot.png").exists()) == (0, False)


def test_a_page_that_scrolls_down_fits_only_below_the_desk_width(
    capsys: pytest.CaptureFixture[str],
) -> None:
    seen = {"sideways": False, "down": True, "past": "main#app"}
    assert (shot.fit(seen, 900, 600), shot.fit(seen, 899, 600)) == (False, True)
    said = "FAIL fits 900x600: main#app goes past the screen\nPASS fits 899x600\n"
    assert capsys.readouterr().out == said
