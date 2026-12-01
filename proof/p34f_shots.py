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
SPECIMENS = (("pc", 1366, 768), ("phone", 390, 844))
OUT = Path(sys.argv[1])
TREES = {name: Path(path) for name, path in (arg.split("=", 1) for arg in sys.argv[2:])}
LINES = ("s-latin", "s-ext", "s-viet")

FONTS_JS = """
(async () => {
  const wanted = [["Archivo", "Ritmelli"], ["Archivo", "\\u0141\\u0122"], ["Archivo", "\\u1EBF\\u1EC7"], ["Jersey 10", "Ritmelli"]];
  const loads = await Promise.allSettled(wanted.map(([f, t]) => document.fonts.load(`16px "${f}"`, t)));
  const faces = [...document.fonts].map((f) => ({ family: f.family, range: f.unicodeRange.slice(0, 14), status: f.status }));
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
  return { body: getComputedStyle(document.body).fontFamily, loads: loads.map((l) => l.status), faces, served };
})()
"""

SPECIMEN_JS = """
(async () => {
  const box = document.createElement("div");
  box.id = "specimen";
  box.style.cssText = "position:fixed;inset:16px;background:#EEE3CF;color:#2A1812;padding:16px;font-size:34px;line-height:1.3;overflow:hidden";
  for (const [id, family, text] of [
    ["s-latin", "", "Ritmelli: the deck, the queue and the mix 0123456789"],
    ["s-ext", "", "\\u0141\\u00f3d\\u017a, \\u0122irts, \\u0160ablona \\u0100\\u0101"],
    ["s-viet", "", "Ti\\u1EBFng Vi\\u1EC7t: Ritmelli ph\\u00e1t nh\\u1EA1c"],
    ["s-jersey", "\\"Jersey 10\\", system-ui", "JERSEY 10 Ritmelli 12:34"],
    ["s-fallback", "system-ui, sans-serif", "system-ui (the font of the base) Ritmelli 0123"],
  ]) {
    const line = document.createElement("div");
    line.id = id;
    if (family) line.style.fontFamily = family;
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

    async def drawn_with(self) -> dict[str, list[dict]]:
        root = (await self.call("DOM.getDocument", depth=-1))["root"]["nodeId"]
        used = {}
        for line in (*LINES, "s-jersey", "s-fallback"):
            node = (await self.call("DOM.querySelector", nodeId=root, selector=f"#{line}"))["nodeId"]
            fonts = (await self.call("CSS.getPlatformFontsForNode", nodeId=node))["fonts"]
            used[line] = [
                {"family": f["familyName"], "custom": f["isCustomFont"], "glyphs": f["glyphCount"]} for f in fonts
            ]
        return used


def start_mock(tree: Path) -> tuple[subprocess.Popen, dict]:
    env = {**os.environ, "PYTHONPATH": str(tree / "src")}
    app = subprocess.Popen(
        [sys.executable, "-m", "ritmelli.app", "--mock"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env, cwd=tree,
    )
    ports = json.loads(app.stdout.readline())
    folder = subprocess.run(
        [sys.executable, "-c", "from ritmelli.transports.screen import ui_folder; print(ui_folder())"],
        env=env, cwd=tree, capture_output=True, text=True, check=True,
    ).stdout.strip()
    print(f"  --mock of {tree.name} serves {Path(folder).relative_to(tree.parent)}")
    return app, {"pc": ports["pc"], "phone": ports["phone"]}


async def browser() -> tuple[subprocess.Popen, Tab, aiohttp.ClientSession, str]:
    profile = tempfile.mkdtemp(prefix="p34f-browser-")
    chrome = os.environ.get("P34F_BROWSER") or shutil.which("google-chrome") or shutil.which("chrome")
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


def tree_digest(tree: Path, url: str) -> str:
    file = tree / "ui" / "src" / url.split("/t/ritmelli/src/", 1)[1]
    return hashlib.sha256(file.read_bytes()).hexdigest() if file.exists() else "no such file in the tree"


async def run_tree(name: str, tree: Path, report: dict) -> None:
    print(f"== {name}: {tree.name}")
    app, ports = start_mock(tree)
    process, tab, session, profile = await browser()
    try:
        await tab.call("Page.enable")
        await tab.call("DOM.enable")
        await tab.call("CSS.enable")
        shots = {}
        for role in ("pc", "phone"):
            for width, height in SIZES:
                shown = await tab.open(ports[role] + "/t/ritmelli/", width, height)
                png = OUT / f"{name}-{role}-{width}x{height}.png"
                key = png.name.split("-", 1)[1]
                shots[key] = await tab.shoot(png)
                print(f"  {png.name}: data-role={shown} data-ready=1 sha256={shots[key][:16]}")
        await tab.open(ports["pc"] + "/t/ritmelli/", 1366, 768)
        fonts = await tab.value(FONTS_JS)
        print(f"  body font-family: {fonts['body']}")
        print(f"  document.fonts.load (Archivo latin, latin-ext, vietnamese; Jersey 10): {fonts['loads']}")
        for face in fonts["faces"]:
            print(f"  face {face['family']} [{face['range']}...] status={face['status']}")
        if not fonts["faces"]:
            print("  no face in document.fonts")
        for item in fonts["served"]:
            local = tree_digest(tree, item["url"])
            same = "same bytes as the tree" if item["sha256"] == local else f"tree: {local[:16]}"
            print(f"  GET {item['url']} -> {item['status']}, {item['bytes']} bytes, sha256={item['sha256'][:16]} ({same})")
        specimens = {}
        drawn = {}
        for role, width, height in SPECIMENS:
            await tab.open(ports[role] + "/t/ritmelli/", width, height)
            await tab.value(SPECIMEN_JS)
            png = OUT / f"{name}-specimen-{role}-{width}x{height}.png"
            specimens[f"{role}-{width}x{height}"] = await tab.shoot(png)
            drawn[role] = await tab.drawn_with()
            print(f"  {png.name} sha256={specimens[f'{role}-{width}x{height}'][:16]}")
            for line, used in drawn[role].items():
                print(f"    #{line} drawn with {used}")
        report[name] = {"shots": shots, "specimens": specimens, "fonts": fonts, "drawn": drawn}
    finally:
        await tab.ws.close()
        await session.close()
        process.terminate()
        process.wait(timeout=10)
        app.stdin.close()
        app.wait(timeout=10)
        shutil.rmtree(profile, ignore_errors=True)


def only(used: list[dict], family: str) -> bool:
    return bool(used) and all(f["family"].startswith(family) and f["custom"] for f in used)


async def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    report: dict = {}
    for name, tree in TREES.items():
        await run_tree(name, tree, report)
    (OUT / "report.json").write_text(json.dumps(report, indent=1), "utf-8")
    print("== compare")
    bad = 0
    before, after = report.get("before"), report.get("after")
    if before and after:
        for key, digest in after["shots"].items():
            print(f"  {key}: {'same' if digest == before['shots'][key] else 'different'} before and after")
        for key, digest in after["specimens"].items():
            differ = digest != before["specimens"][key]
            print(f"  specimen {key}: {'different' if differ else 'SAME'} before and after")
            bad += not differ
        for role in ("pc", "phone"):
            for line in LINES:
                now, then = after["drawn"][role][line], before["drawn"][role][line]
                ok = only(now, "Archivo") and not any(f["family"].startswith("Archivo") for f in then)
                print(f"  {role} #{line}: after {[f['family'] for f in now]}, before {[f['family'] for f in then]}: {'PASS' if ok else 'FAIL'}")
                bad += not ok
            jersey = only(after["drawn"][role]["s-jersey"], "Jersey 10")
            print(f"  {role} #s-jersey after: {[f['family'] for f in after['drawn'][role]['s-jersey']]}: {'PASS' if jersey else 'FAIL'}")
            bad += not jersey
        body = after["fonts"]["body"].replace('"', "")
        print(f"  after body font-family: {body}; before: {before['fonts']['body']}")
        bad += not body.startswith("Archivo")
        faces = after["fonts"]["faces"]
        loaded = [f for f in faces if f["status"] == "loaded"]
        print(f"  after: {len(loaded)} of {len(faces)} faces loaded; before: {len(before['fonts']['faces'])} faces")
        bad += len(faces) != 4 or len(loaded) != 4 or bool(before["fonts"]["faces"])
        served = after["fonts"]["served"]
        bad += len(served) != 4 or any(s["status"] != 200 for s in served)
    if "planted" in report:
        errors = [f for f in report["planted"]["fonts"]["faces"] if f["status"] == "error"]
        latin = report["planted"]["drawn"]["pc"]["s-latin"]
        print(f"  planted: faces with status error: {[(f['family'], f['range']) for f in errors]}")
        print(f"  planted: pc #s-latin drawn with {[f['family'] for f in latin]}")
        bad += len(errors) != 1 or only(latin, "Archivo")
    print("RESULT", "FAIL" if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
