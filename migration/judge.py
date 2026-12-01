import argparse
import contextlib
import json
import os
import socket
import subprocess
import sys
import time
from collections.abc import Callable, Generator
from contextlib import contextmanager
from http.client import HTTPConnection, HTTPResponse
from pathlib import Path
from typing import IO, Any, cast

NEW = [sys.executable, "-m", "ritmelli.app", "--mock"]
DISCS = {"r1": ("One", 40), "r2": ("Two", 40), "ends": ("Ends", 3)}
START_TIMEOUT = 60.0
READ_TIMEOUT = 10.0
STOP_TIMEOUT = 2.0
POLL = 0.05
REFUSED = 2


def _within(seconds: float, look: Callable[[], bool]) -> bool:
    end = time.monotonic() + seconds
    while not look():
        if time.monotonic() >= end:
            return False
        time.sleep(POLL)
    return True


def _shelf(library: Path) -> None:
    library.mkdir(parents=True)
    shelf: list[dict[str, object]] = []
    for disc, (title, seconds) in DISCS.items():
        tone, wav = f"sine=duration={seconds}", library / f"{disc}.wav"
        subprocess.check_call(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", tone, wav])
        blank = {"youtube_id": None, "thumb": None, "channel": None, "added": ""}
        shelf.append({"id": disc, "title": title, "duration": seconds, **blank})
    files = [{**each, "file": f"{each['id']}.wav", "last_pos": 0} for each in shelf]
    (library / "library.json").write_text(json.dumps(files), "utf-8")


def _asked(base: str, path: str) -> HTTPResponse:
    door = HTTPConnection(base, timeout=READ_TIMEOUT)
    door.request("GET", path)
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


def _started(args: argparse.Namespace) -> None:
    folders = {side: args.scratch / side / "start" for side in ("old", "new")}
    for folder in folders.values():
        folder.mkdir(parents=True)
    logs = {side: folder / "out.log" for side, folder in folders.items()}
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    flags = f"--mock --port {port} --no-browser --so-local --stop-on-stdin-eof".split()
    server = [args.python, args.old / "server.py", *flags, "--data-dir", folders["old"]]
    env = {**os.environ, "LOCALAPPDATA": str(args.scratch)}
    with (
        _child(server, logs["old"], env) as old_app,
        _child(NEW, logs["new"], env) as new_app,
    ):
        old = f"127.0.0.1:{port}"
        _ready(
            "old", old_app, lambda: bool(logs["old"].stat().st_size) and _marked(old)
        )
        _ready("new", new_app, lambda: _served(logs["new"]))


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="judge.py")
    for flag in ("--old", "--python", "--scratch"):
        parser.add_argument(flag, type=Path, required=True)
    args = parser.parse_args(argv)
    args.scratch = args.scratch.resolve()
    local = Path(os.environ["LOCALAPPDATA"]).resolve()
    if args.scratch.is_relative_to(local):
        print(f"--scratch {args.scratch} is under {local}")
        return REFUSED
    if any(args.scratch.glob("*")):
        print(f"--scratch {args.scratch} is not empty")
        return REFUSED
    _shelf(args.scratch / "Ritmelli" / "library")
    try:
        _started(args)
    except RuntimeError as error:
        print(f"FAIL start: {error}")
        return 1
    print("PASS start")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
