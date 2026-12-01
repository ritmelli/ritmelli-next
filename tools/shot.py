import asyncio
import base64
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Mapping
from pathlib import Path
from subprocess import PIPE
from typing import IO, Any, cast

import aiohttp

from ritmelli.transports.screen import PAGE

READY = 10.0
EXPECT = 5.0
DESK = 900
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
MOCK = (sys.executable, "-m", "ritmelli.app", "--mock", "--seed")
FLAGS = (
    "--headless=new",
    "--remote-debugging-port=0",
    "--lang=en-US",
    "--hide-scrollbars",
)
OPTIONS = ("--seed", "--role", "--size", "--out")
LISTENING = b"DevTools listening on "
PAIR = re.compile(r"((?:[^=\[]|\[[^\]]*\])*)=(.*)")
EVALUATE = {"awaitPromise": True, "returnByValue": True}
MOUSE = {"button": "left", "clickCount": 1}
SCREEN = {"deviceScaleFactor": 1, "mobile": False}
LATER = "new Promise((done) => setTimeout(done, 50)).then(() => {})"
LOADED = "() => document.body?.dataset.ready === '1'"
SEEN = """(selector, text) =>
  document.querySelector(selector)?.textContent.includes(text)"""
CENTER = """(selector) => {
  const box = document.querySelector(selector)?.getBoundingClientRect();
  return box && [box.x + box.width / 2, box.y + box.height / 2];
}"""
TYPED = """(selector, text) => {
  const field = document.querySelector(selector);
  if (field) field.value = text;
  return Boolean(field?.dispatchEvent(new Event("input", { bubbles: true })));
}"""
FITS = """() => {
  const all = [...document.querySelectorAll("body, body *")].map((each) => [each, each.getBoundingClientRect()]);
  const [past] = all.find(([, box]) => box.right > innerWidth + 1) ?? all.find(([, box]) => box.bottom > innerHeight + 1) ?? [];
  const page = document.documentElement;
  const name = past ? past.localName + (past.id && "#" + past.id) : "";
  return { sideways: page.scrollWidth > innerWidth + 1, down: page.scrollHeight > innerHeight + 1, past: name };
}"""


def called(function: str, /, *args: str) -> str:
    return f"({function})(...{json.dumps(args)})"


def split(value: str, /) -> tuple[str, str]:
    found = PAIR.fullmatch(value)
    return (found[1], found[2]) if found else (value, "")


def said(ok: bool, what: str, /) -> bool:
    print("PASS" if ok else "FAIL", what)
    return ok


def fit(seen: dict[str, Any], width: int, height: int, /) -> bool:
    ok = not seen["sideways"] and (width < DESK or not seen["down"])
    past = "" if ok else f": {seen['past']} goes past the screen"
    return said(ok, f"fits {width}x{height}{past}")


type Given = dict[str, str]
type Pairs = list[tuple[str, str]]


class Tab:
    def __init__(self, socket: aiohttp.ClientWebSocketResponse, /) -> None:
        self.socket = socket
        self.session: dict[str, str] = {}

    async def call(self, method: str, args: Mapping[str, object], /) -> dict[str, Any]:
        sent = {"id": 1, "method": method, "params": args, **self.session}
        await self.socket.send_json(sent)
        while True:
            reply = await self.socket.receive_json()
            if reply.get("id") == 1:
                return reply.get("result", {})

    async def value(self, code: str, /) -> Any:
        reply = await self.call("Runtime.evaluate", {"expression": code, **EVALUATE})
        return reply.get("result", {}).get("value")

    async def until(self, seconds: float, check: str, /) -> bool:
        end, found = time.monotonic() + seconds, False
        while not found and time.monotonic() < end:
            found = bool(await self.value(LATER.format(check)))
        return found

    async def click(self, selector: str, /) -> bool:
        point = await self.value(called(CENTER, selector))
        for kind in ("mousePressed", "mouseReleased") if point else ():
            at = {"type": kind, "x": point[0], "y": point[1]}
            await self.call("Input.dispatchMouseEvent", at | MOUSE)
        return bool(point)

    async def typed(self, value: str, /) -> bool:
        return bool(await self.value(called(TYPED, *split(value))))

    async def expect(self, value: str, /) -> bool:
        return await self.until(EXPECT, called(SEEN, *split(value)))

    async def shown(self, url: str, given: Given, steps: Pairs, /) -> int:
        width, height = map(int, given["--size"].split("x"))
        target = await self.call("Target.createTarget", {"url": "about:blank"})
        attach = {"targetId": target["targetId"], "flatten": True}
        attached = await self.call("Target.attachToTarget", attach)
        self.session = {"sessionId": attached["sessionId"]}
        metrics = {"width": width, "height": height, **SCREEN}
        await self.call("Emulation.setDeviceMetricsOverride", metrics)
        await self.call("Page.navigate", {"url": url})
        if not said(await self.until(READY, called(LOADED)), "ready"):
            return 1
        passed = [
            said(await STEPS[word](self, value), f"{word} {value}".rstrip())
            for word, value in steps
        ]
        passed.append(fit(await self.value(called(FITS)), width, height))
        shot = await self.call("Page.captureScreenshot", {"format": "png"})
        Path(given["--out"]).write_bytes(base64.b64decode(shot["data"]))
        return int(not all(passed))


STEPS = {
    "--click": Tab.click,
    "--type": Tab.typed,
    "--expect": Tab.expect,
}


def browser(profile: str, /) -> list[str]:
    return [shutil.which("google-chrome") or EDGE, *FLAGS, f"--user-data-dir={profile}"]


async def shoot(argv: list[str], /) -> int:
    words = iter(argv)
    pairs = [(word, next(words)) for word in words]
    given, steps = dict(pairs), [pair for pair in pairs if pair[0] not in OPTIONS]
    with (
        subprocess.Popen([*MOCK, given["--seed"]], stdin=PIPE, stdout=PIPE) as mock,
        tempfile.TemporaryDirectory() as profile,
        subprocess.Popen(browser(profile), stderr=PIPE) as opened,
    ):
        try:
            ports = json.loads(cast(IO[bytes], mock.stdout).readline())
            lines = cast(IO[bytes], opened.stderr)
            found = next((line for line in lines if line.startswith(LISTENING)), b"")
            if not said(bool(found), "browser"):
                return 1
            address = found.removeprefix(LISTENING).strip().decode()
            async with (
                aiohttp.ClientSession() as session,
                session.ws_connect(address, max_msg_size=0) as socket,
            ):
                url = ports[given["--role"]] + PAGE
                return await Tab(socket).shown(url, given, steps)
        finally:
            opened.kill()


if __name__ == "__main__":
    sys.exit(asyncio.run(shoot(sys.argv[1:])))
