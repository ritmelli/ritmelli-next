import asyncio
import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import aiohttp

SIZES = ((1366, 768), (1920, 1080), (390, 844))
OUT = Path(sys.argv[1])
TREES = {name: Path(path) for name, path in (arg.split("=", 1) for arg in sys.argv[2:])}

FONTS_JS = """
(async () => {
  const families = ["VT323", "Silkscreen", "DSEG14"];
  const text = "A\\u0100\\u1EA0";
  const loads = await Promise.allSettled(families.map((f) => document.fonts.load(`16px "${f}"`, text)));
  const faces = [...document.fonts]
    .filter((f) => families.includes(f.family.replaceAll('"', "")))
    .map((f) => ({ family: f.family, range: f.unicodeRange.slice(0, 22), status: f.status }));
  const sheet = [...document.styleSheets].find((s) => s.href && s.href.endsWith("base.css"));
  const urls = [...sheet.cssRules]
    .filter((r) => r instanceof CSSFontFaceRule)
    .map((r) => new URL(r.style.getPropertyValue("src").match(/url\\("?([^")]+)"?\\)/)[1], sheet.href).href);
  const served = [];
  for (const url of urls) {
    const response = await fetch(url);
    const bytes = await response.arrayBuffer();
    const digest = await crypto.subtle.digest("SHA-256", bytes);
    served.push({
      url: new URL(url).pathname,
      status: response.status,
      bytes: bytes.byteLength,
      sha256: [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join(""),
    });
  }
  return { loads: loads.map((l) => l.status), faces, served };
})()
"""

SPECIMEN_JS = """
(async () => {
  const box = document.createElement("div");
  box.style.cssText = "position:fixed;inset:24px;background:#EEE3CF;color:#2A1812;padding:24px;font-size:44px;line-height:1.3";
  for (const [family, text] of [
    ["VT323", "VT323 12:34 Ritmelli A\\u0100\\u1EA0"],
    ["Silkscreen", "Silkscreen PEDAL plate"],
    ["DSEG14", "88:88 DSEG14 VOICE"],
    ["monospace", "monospace (the fallback) 12:34"],
  ]) {
    const line = document.createElement("div");
    line.style.fontFamily = `"${family}", monospace`;
    line.textContent = text;
    box.append(line);
  }
  document.body.append(box);
  await document.fonts.ready;
  await new Promise((r) => setTimeout(r, 300));
  return true;
})()
"""


class Tab:
    def __init__(self, ws: aiohttp.ClientWebSocketResponse) -> None:
        self.ws = ws
        self.next = 0

    async def call(self, method: str, **params: object) -> dict:
        self.next += 1
        await self.ws.send_json({"id": self.next, "method": method, "params": params})
        while True:
            reply = await self.ws.receive_json(timeout=30)
            if reply.get("id") == self.next:
                if "error" in reply:
                    raise RuntimeError(f"{method}: {reply['error']}")
                return reply["result"]

    async def value(self, expression: str) -> object:
        result = await self.call(
            "Runtime.evaluate", expression=expression, awaitPromise=True, returnByValue=True
        )
        if "exceptionDetails" in result:
            raise RuntimeError(json.dumps(result["exceptionDetails"])[:400])
        return result["result"].get("value")

    async def open(self, url: str, width: int, height: int) -> str:
        await self.call(
            "Emulation.setDeviceMetricsOverride",
            width=width, height=height, deviceScaleFactor=1, mobile=width < 600,
        )
        started = await self.value("Date.now()")
        await self.call("Page.navigate", url=url)
        for _ in range(100):
            await asyncio.sleep(0.1)
            ready = await self.value(
                f"performance.timeOrigin >= {started} && location.href === {json.dumps(url)}"
                " && document.readyState === 'complete' && document.body && document.body.dataset.ready === '1'"
                " ? document.body.dataset.role : ''"
            )
            if ready:
                return str(ready)
        raise RuntimeError(f"{url} never set data-ready")

    async def shoot(self, png: Path) -> str:
        data = base64.b64decode((await self.call("Page.captureScreenshot", format="png"))["data"])
        png.write_bytes(data)
        return hashlib.sha256(data).hexdigest()


def start_mock(tree: Path) -> tuple[subprocess.Popen, dict]:
    env = {**os.environ, "PYTHONPATH": str(tree / "src")}
    app = subprocess.Popen(
        [sys.executable, "-m", "ritmelli.app", "--mock"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env, cwd=tree,
    )
    line = app.stdout.readline()
    ports = json.loads(line)
    folder = subprocess.run(
        [sys.executable, "-c", "from ritmelli.transports.screen import ui_folder; print(ui_folder())"],
        env=env, cwd=tree, capture_output=True, text=True, check=True,
    ).stdout.strip()
    print(f"  --mock of {tree.name} serves {Path(folder).relative_to(tree.parent)}")
    return app, {"pc": ports["pc"], "phone": ports["phone"]}


async def browser() -> tuple[subprocess.Popen, Tab, aiohttp.ClientSession, str]:
    profile = tempfile.mkdtemp(prefix="p34g-chrome-")
    chrome = os.environ.get("P34G_BROWSER") or shutil.which("google-chrome") or shutil.which("chrome")
    process = subprocess.Popen(
        [chrome, "--headless=new", "--no-sandbox", "--remote-debugging-port=0", f"--user-data-dir={profile}",
         "--lang=en-US", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check", "about:blank"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    port_file = Path(profile) / "DevToolsActivePort"
    for _ in range(200):
        if port_file.exists() and port_file.read_text().strip():
            break
        await asyncio.sleep(0.05)
    port = port_file.read_text().split()[0]
    session = aiohttp.ClientSession()
    async with session.get(f"http://127.0.0.1:{port}/json/list") as response:
        pages = [t for t in await response.json() if t["type"] == "page"]
    ws = await session.ws_connect(pages[0]["webSocketDebuggerUrl"], max_msg_size=0)
    print(f"  browser: {(await (await session.get(f'http://127.0.0.1:{port}/json/version')).json())['Browser']}")
    return process, Tab(ws), session, profile


async def run_tree(name: str, tree: Path, report: dict) -> None:
    print(f"== {name}: {tree.name}")
    app, ports = start_mock(tree)
    process, tab, session, profile = await browser()
    try:
        await tab.call("Page.enable")
        shots = {}
        for role in ("pc", "phone"):
            for width, height in SIZES:
                url = ports[role] + "/t/ritmelli/"
                shown = await tab.open(url, width, height)
                png = OUT / f"{name}-{role}-{width}x{height}.png"
                shots[png.name.split("-", 1)[1]] = await tab.shoot(png)
                print(f"  {png.name}: data-role={shown} data-ready=1 sha256={shots[png.name.split('-', 1)[1]][:16]}")
        await tab.open(ports["pc"] + "/t/ritmelli/", 1366, 768)
        fonts = await tab.value(FONTS_JS)
        print(f"  document.fonts.load: {fonts['loads']}")
        for face in fonts["faces"]:
            print(f"  face {face['family']} [{face['range']}...] status={face['status']}")
        if not fonts["faces"]:
            print("  no face of VT323, Silkscreen or DSEG14 in document.fonts")
        for item in fonts["served"]:
            local = hashlib.sha256((tree / "ui" / "src" / item["url"].split("/t/ritmelli/src/", 1)[1]).read_bytes()).hexdigest() if (tree / "ui" / "src" / item["url"].split("/t/ritmelli/src/", 1)[1]).exists() else "no such file in the tree"
            same = "same bytes as the tree" if item["sha256"] == local else f"tree: {local[:16]}"
            print(f"  GET {item['url']} -> {item['status']}, {item['bytes']} bytes, sha256={item['sha256'][:16]} ({same})")
        await tab.value(SPECIMEN_JS)
        specimen = await tab.shoot(OUT / f"{name}-specimen-1366x768.png")
        print(f"  {name}-specimen-1366x768.png sha256={specimen[:16]}")
        report[name] = {"shots": shots, "specimen": specimen, "fonts": fonts}
    finally:
        await tab.ws.close()
        await session.close()
        process.terminate()
        process.wait(timeout=10)
        app.stdin.close()
        app.wait(timeout=10)
        shutil.rmtree(profile, ignore_errors=True)


async def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    report: dict = {}
    for name, tree in TREES.items():
        await run_tree(name, tree, report)
    (OUT / "report.json").write_text(json.dumps(report, indent=1), "utf-8")
    print("== compare")
    before, after = report.get("before"), report.get("after")
    bad = 0
    if before and after:
        for key, digest in after["shots"].items():
            same = digest == before["shots"][key]
            print(f"  {key}: {'same' if same else 'DIFFERENT'} before and after")
            bad += not same
        print(f"  specimen: {'same' if after['specimen'] == before['specimen'] else 'different'} before and after")
        bad += after["specimen"] == before["specimen"]
        faces = after["fonts"]["faces"]
        loaded = [f for f in faces if f["status"] == "loaded"]
        print(f"  after: {len(loaded)} of {len(faces)} faces loaded")
        bad += len(faces) != 5 or len(loaded) != 5
        served = after["fonts"]["served"]
        bad += len(served) != 5 or any(s["status"] != 200 for s in served)
        bad += bool(before["fonts"]["faces"])
    if "planted" in report:
        errors = [f for f in report["planted"]["fonts"]["faces"] if f["status"] == "error"]
        print(f"  planted: faces with status error: {[(f['family'], f['range']) for f in errors]}")
        bad += len(errors) != 1
    print("RESULT", "FAIL" if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
