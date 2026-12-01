import asyncio
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from aiohttp import ClientSession, DummyCookieJar

HERE = Path(__file__).parent
TREE = Path(sys.argv[1])
TAG = sys.argv[2]
COOKIE = "ritmelli_celular"
SECOND = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\+00:00$")


def keyed(key):
    return {"Cookie": f"{COOKIE}={key}"}


async def heard(response):
    event = await response.content.readuntil(b"\n\n")
    name, data = event.decode().strip().splitlines()
    return name.removeprefix("event: "), json.loads(data.removeprefix("data: "))


async def pc_now(s, pc):
    async with s.get(pc + "/api/events") as r:
        await heard(r)
        _, now = await heard(r)
    return now["rev"], {p["id"]: p.get("seen") for p in now["state"]["pairing"].get("phones", [])}


async def talk(ports):
    pc, public = ports["pc"], ports["public"]
    out = []
    async with ClientSession(cookie_jar=DummyCookieJar()) as s:
        rev0, seen0 = await pc_now(s, pc)
        out.append(f"start rev={rev0} seen={seen0}")
        async with s.get(public + "/t/ritmelli/", headers=keyed("key-one")) as r:
            page_status = r.status
            await r.read()
        rev1, seen1 = await pc_now(s, pc)
        out.append(f"page with cookie one: status={page_status} rev={rev1} seen={seen1}")
        for _ in range(2):
            async with s.get(public + "/api/contract", headers=keyed("key-one")) as r:
                await r.read()
        rev2, seen2 = await pc_now(s, pc)
        out.append(f"two /api/contract with cookie one: rev={rev2} seen={seen2}")
        async with s.get(public + "/api/contract", headers=keyed("key-two")) as r:
            await r.read()
        rev3, seen3 = await pc_now(s, pc)
        out.append(f"/api/contract with cookie two: rev={rev3} seen={seen3}")
        utc = {k: bool(v and SECOND.match(v)) for k, v in seen3.items()}
        out.append(f"seen is UTC to the second: {utc}")
        async with (
            s.get(public + "/api/events", headers=keyed("key-one")) as left,
            s.get(public + "/api/events", headers=keyed("key-two")) as stays,
        ):
            for each in (left, stays):
                caps = await heard(each)
                first = await heard(each)
                out.append(f"events open: {caps[0]} role={caps[1]['role']} then {first[0]} rev={first[1]['rev']}")
            t0 = time.perf_counter()
            async with s.post(pc + "/api/command/disconnect", json={"id": "p1"}) as r:
                said = await r.json()
            got = await asyncio.wait_for(heard(left), 5)
            t1 = time.perf_counter()
            try:
                rest = await asyncio.wait_for(left.content.read(), 1)
            except TimeoutError:
                rest = "still open after 1 s"
            t2 = time.perf_counter()
            other = await asyncio.wait_for(heard(stays), 5)
            out.append(f"disconnect p1 on pc: ok={said['ok']} rev={said['rev']}")
            out.append(f"first phone events: {got[0]} {got[1]} after {(t1 - t0) * 1000:.0f} ms; ended={rest == b''} ({rest if isinstance(rest, str) else 'stream closed'}) after {(t2 - t0) * 1000:.0f} ms")
            out.append(f"second phone events: {other[0]} rev={other[1]['rev']} phones={[p['id'] for p in other[1]['state'].get('pairing', {}).get('phones', [])]}")
    return out


def main():
    seed = HERE / f"seed-{TAG}.json"
    phones = [
        {"id": pid, "name": "Phone", "since": "", "seen": "", "key_hash": hashlib.sha256(key.encode()).hexdigest()}
        for pid, key in (("p1", "key-one"), ("p2", "key-two"))
    ]
    seed.write_text(json.dumps({"pairing": {"phones": phones}}), "utf-8")
    local = HERE / f"localappdata-{TAG}"
    local.mkdir(exist_ok=True)
    env = {**os.environ, "LOCALAPPDATA": str(local)}
    child = subprocess.Popen(
        [sys.executable, "-m", "ritmelli.app", "--mock", "--seed", str(seed)],
        cwd=TREE, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    try:
        ports = json.loads(child.stdout.readline())
        lines = asyncio.run(talk(ports))
        print("\n".join(lines))
    finally:
        try:
            child.stdin.close()
            child.wait(10)
        except Exception:
            child.kill()
            child.wait(10)
        print(f"mock exit code {child.returncode}")
        print("stderr tail:", (child.stderr.read() or "")[-300:].strip() or "(empty)")
        print("draft LOCALAPPDATA files:", [str(p.relative_to(local)) for p in local.rglob("*")])


for _ in range(int(sys.argv[3]) if len(sys.argv) > 3 else 1):
    main()
