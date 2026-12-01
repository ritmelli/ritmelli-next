import argparse
import contextlib
import json
import os
import socket
import subprocess
import sys
import time
import tomllib
from collections.abc import Callable, Generator
from contextlib import contextmanager
from functools import partial
from http.client import HTTPConnection, HTTPResponse
from pathlib import Path
from typing import IO, Any, cast

import new
import old

SCRIPTS = Path(__file__).with_name("scripts")
NEW = [sys.executable, "-m", "ritmelli.app", "--mock"]
DISCS = {"r1": ("One", 40), "r2": ("Two", 40), "ends": ("Ends", 3)}
SIDES = {"old": (old.look, old.ACTIONS), "new": (new.look, new.ACTIONS)}
START_TIMEOUT = 60.0
READ_TIMEOUT = 10.0
STOP_TIMEOUT = 2.0
TONE_TIMEOUT = 30.0
POLL = 0.05
REFUSED = 2


def _within(seconds: float, look: Callable[[], bool]) -> bool:
    end = time.monotonic() + seconds
    while not look():
        if time.monotonic() >= end:
            return False
        time.sleep(POLL)
    return True


def _shelf(library: Path) -> list[dict[str, object]]:
    library.mkdir(parents=True)
    shelf: list[dict[str, object]] = []
    for disc, (title, seconds) in DISCS.items():
        tone, wav = f"sine=duration={seconds}", library / f"{disc}.wav"
        ffmpeg = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", tone, wav]
        subprocess.check_call(ffmpeg, timeout=TONE_TIMEOUT)
        blank = {"youtube_id": None, "thumb": None, "channel": None, "added": ""}
        shelf.append({"id": disc, "title": title, "duration": seconds, **blank})
    files = [{**each, "file": f"{each['id']}.wav", "last_pos": 0} for each in shelf]
    (library / "library.json").write_text(json.dumps(files), "utf-8")
    return shelf


def _asked(base: str, path: str, body: object = None, verb: str = "") -> HTTPResponse:
    door = HTTPConnection(base, timeout=READ_TIMEOUT)
    sent = None if body is None else json.dumps(body)
    door.request(verb or ("GET" if sent is None else "POST"), path, sent)
    return door.getresponse()


def _marked(base: str) -> bool:
    return json.loads(_asked(base, "/api/state").read()).get("mock") is True


def _ports(log: Path) -> Any:
    return json.loads(log.read_text("utf-8").partition("\n")[0])


def _served(log: Path) -> bool:
    base = _ports(log)["pc"].removeprefix("http://")
    return _asked(base, "/api/contract").status == 200


@contextmanager
def _child(
    command: list[Any], log: Path, env: dict[str, str]
) -> Generator[subprocess.Popen[bytes]]:
    with log.open("wb") as out:
        app = subprocess.Popen(
            command, env=env, stdin=subprocess.PIPE, stdout=out, stderr=out
        )
    try:
        yield app
    finally:
        cast(IO[bytes], app.stdin).close()
        with contextlib.suppress(subprocess.TimeoutExpired):
            app.wait(STOP_TIMEOUT)
        app.kill()
        app.wait()


def _ready(name: str, app: subprocess.Popen[bytes], look: Callable[[], bool]) -> None:
    def done() -> bool:
        ready = [app.poll() is not None]
        with contextlib.suppress(OSError, ValueError):
            ready.append(look())
        return any(ready)

    if not _within(START_TIMEOUT, done):
        raise RuntimeError(f"the {name} app was not ready in {START_TIMEOUT:g} s")
    if app.poll() is not None:
        raise RuntimeError(f"the {name} app exited with {app.returncode}")


@contextmanager
def _apps(
    args: argparse.Namespace, name: str, seed: object
) -> Generator[dict[str, str]]:
    folders = {side: args.scratch / side / name for side in ("old", "new")}
    for folder in folders.values():
        folder.mkdir(parents=True)
    logs = {side: folder / "out.log" for side, folder in folders.items()}
    seeded = folders["new"] / "seed.json"
    seeded.write_text(json.dumps(seed), "utf-8")
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    flags = f"--mock --port {port} --no-browser --so-local --stop-on-stdin-eof".split()
    server = [args.python, args.old / "server.py", *flags, "--data-dir", folders["old"]]
    env = {**os.environ, "LOCALAPPDATA": str(args.scratch)}
    with (
        _child(server, logs["old"], env) as old_app,
        _child([*NEW, "--seed", seeded], logs["new"], env) as new_app,
    ):
        base = f"127.0.0.1:{port}"
        _ready(
            "old", old_app, lambda: bool(logs["old"].stat().st_size) and _marked(base)
        )
        _ready("new", new_app, lambda: _served(logs["new"]))
        yield {"old": base, "new": _ports(logs["new"])["pc"].removeprefix("http://")}


def _settled(
    name: str, read: Callable[[], dict[str, object]], step: dict[str, Any]
) -> Any:
    expect: dict[str, object] = step["expect"]
    seen: dict[str, object] = {}

    def right() -> bool:
        seen.update(read())
        return all(seen[key] == value for key, value in expect.items())

    if not _within(READ_TIMEOUT, right):
        wait = f"in {READ_TIMEOUT:g} s"
    elif "hold_s" in step and _within(step["hold_s"], lambda: not right()):
        wait = f"for {step['hold_s']:g} s"
    else:
        return seen
    key = next(key for key, value in expect.items() if seen[key] != value)
    said = f"{json.dumps(seen[key])} expected {json.dumps(expect[key])}"
    raise RuntimeError(f"{name} {key}={said} {wait}")


def _stepped(bases: dict[str, str], observe: list[str], step: dict[str, Any]) -> None:
    observe = step.get("observe", observe)
    seen: dict[str, Any] = {}
    for name, (look, actions) in SIDES.items():
        ask = partial(_asked, bases[name])
        answered: object = {}
        if "action" in step:
            try:
                reply = actions[step["action"]](ask, step.get("args", {}))
            except IndexError:
                at = step["args"]["position"]
                raise RuntimeError(f"{name} has no entry at position {at}") from None
            if reply.status != step.get("reply", {}).get(name, 200):
                raise RuntimeError(f"{name} replied {reply.status}")
            answered = json.loads(reply.read())
        seen[name] = _settled(name, partial(look, ask, observe, answered), step)
    for each in observe:
        if seen["old"][each] != seen["new"][each]:
            said = f"old={json.dumps(seen['old'][each])} new={json.dumps(seen['new'][each])}"
            raise RuntimeError(f"{each} {said}")


def _played(
    args: argparse.Namespace, shelf: list[dict[str, object]], script: Path
) -> str:
    played = tomllib.loads(script.read_text("utf-8"))
    steps = [played["setup"], *played["step"]]
    if bare := [n for n, step in enumerate(steps) if not step.get("expect")]:
        return f"FAIL {script.stem} step {bare[0]}: no expect"
    where = script.stem
    try:
        with _apps(args, script.stem, new.seed(played["setup"], shelf)) as bases:
            where = f"{script.stem} step 0"
            old.setup(partial(_asked, bases["old"]), played["setup"])
            for number, step in enumerate(steps):
                where = f"{script.stem} step {number}"
                _stepped(bases, played["observe"], step)
    except RuntimeError as error:
        return f"FAIL {where}: {error}"
    return f"PASS {script.stem}"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="judge.py")
    for flag in ("--old", "--python", "--scratch"):
        parser.add_argument(flag, type=Path, required=True)
    parser.add_argument("scripts", type=Path, nargs="*")
    args = parser.parse_args(argv)
    args.scratch = args.scratch.resolve()
    local = Path(os.environ["LOCALAPPDATA"]).resolve()
    if args.scratch.is_relative_to(local):
        print(f"--scratch {args.scratch} is under {local}")
        return REFUSED
    if any(args.scratch.glob("*")):
        print(f"--scratch {args.scratch} is not empty")
        return REFUSED
    shelf = _shelf(args.scratch / "Ritmelli" / "library")
    failed = False
    for script in args.scripts or SCRIPTS.glob("*.toml"):
        line = _played(args, shelf, script)
        print(line)
        failed |= line.startswith("FAIL")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
