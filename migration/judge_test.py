import json
import runpy
import subprocess
import sys
from collections.abc import Callable
from http.client import HTTPConnection
from pathlib import Path
from types import SimpleNamespace
from typing import Any, ClassVar, cast

import judge
import pytest

OLD = """
import json, os, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

Path(os.environ["LOCALAPPDATA"], "Ritmelli", "library", "library.json").read_text()
SAID = []


class Door(BaseHTTPRequestHandler):
    def do_GET(self):
        SAID.append(len(SAID))
        if SAID[-1]:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(json.dumps({"mock": SAID[-1] > 1}).encode())


port = int(sys.argv[sys.argv.index("--port") + 1])
if port < 1024:
    sys.exit("a well-known port, and not one the OS gave as free")
server = ThreadingHTTPServer(("127.0.0.1", port), Door)
threading.Thread(target=server.serve_forever, daemon=True).start()
print("listening", flush=True)
sys.stdin.read()
sys.exit(0 if 2 in SAID else 4)
"""
NEW = """
import json, os, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

Path(os.environ["LOCALAPPDATA"], "Ritmelli", "library", "library.json").read_text()
ASKED = []


class Door(BaseHTTPRequestHandler):
    def do_GET(self):
        ASKED.append(self.path)
        self.send_response(200 if len(ASKED) > 1 else 404)
        self.end_headers()


server = ThreadingHTTPServer(("127.0.0.1", 0), Door)
threading.Thread(target=server.serve_forever, daemon=True).start()
print(json.dumps({"pc": f"http://127.0.0.1:{server.server_port}"}), flush=True)
sys.stdin.read()
sys.exit(0 if ASKED == ["/api/contract"] * 2 else 4)
"""
RECORDS = [("r1", "One", 40), ("r2", "Two", 40), ("ends", "Ends", 3)]
BLANK = {"youtube_id": None, "thumb": None, "channel": None, "added": ""}


class Spy(subprocess.Popen[bytes]):
    waits: ClassVar[list[float | None]] = []

    def wait(self, timeout: float | None = None) -> int:
        self.waits.append(timeout)
        return super().wait(timeout and 0.5)


class Door(HTTPConnection):
    timeouts: ClassVar[list[float | None]] = []

    def __init__(self, host: str, timeout: float | None) -> None:
        self.timeouts.append(timeout)
        super().__init__(host, timeout=timeout)


type Judged = tuple[int, str, list[Spy], list[list[Any]]]
type Run = Callable[[str, str], Judged]


@pytest.fixture
def run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Run:
    def judged(old: str, new: str) -> Judged:
        apps: list[Spy] = []
        tones: list[list[Any]] = []
        for where, text in {"old/server.py": old, "new.py": new}.items():
            (tmp_path / where).parent.mkdir(exist_ok=True)
            (tmp_path / where).write_text(text, "utf-8")

        def spy(*args: Any, **kwargs: Any) -> Spy:
            apps.append(Spy(*args, **kwargs, cwd=tmp_path))
            return apps[-1]

        monkeypatch.setattr(subprocess, "Popen", spy)
        monkeypatch.setattr(subprocess, "check_call", tones.append)
        monkeypatch.setattr(Spy, "waits", [])
        monkeypatch.setattr(Door, "timeouts", [])
        monkeypatch.setattr(judge, "HTTPConnection", Door)
        monkeypatch.setattr(judge, "NEW", [sys.executable, tmp_path / "new.py"])
        monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
        flags = ["--old", tmp_path / "old", "--python", sys.executable, "--scratch"]
        code = judge.main([str(each) for each in [*flags, tmp_path / "s"]])
        return code, capsys.readouterr().out, apps, tones

    return judged


def test_two_apps_that_answer_pass_start_and_each_exits_by_itself(
    run: Run, tmp_path: Path
) -> None:
    code, out, apps, tones = run(OLD, NEW)
    library = tmp_path / "s" / "Ritmelli" / "library"
    old = cast(list[Any], apps[0].args)
    flags = f"--mock --port {old[4]} --no-browser --so-local --stop-on-stdin-eof"
    assert (code, out, [app.returncode for app in apps]) == (0, "PASS start\n", [0, 0])
    assert old[2:] == [*flags.split(), "--data-dir", tmp_path / "s" / "old" / "start"]
    assert set(Door.timeouts) == {10.0}
    assert [tone[-2:] for tone in tones] == [
        [f"sine=duration={s}", library / f"{disc}.wav"] for disc, _, s in RECORDS
    ]
    assert json.loads((library / "library.json").read_text("utf-8")) == [
        {"id": disc, "title": title, "duration": s, **BLANK}
        | {"file": f"{disc}.wav", "last_pos": 0}
        for disc, title, s in RECORDS
    ]


def test_a_side_that_exits_fails(run: Run) -> None:
    said = "FAIL start: the new app exited with 0\n"
    assert run(OLD, "print('no ports')")[:2] == (1, said)


def test_a_side_that_never_answers_fails_and_is_killed_after_2_s(
    run: Run, monkeypatch: pytest.MonkeyPatch
) -> None:
    slept: list[float] = []
    each_look_takes_2_s = SimpleNamespace(
        sleep=slept.append, monotonic=lambda: 2.0 * len(slept)
    )
    monkeypatch.setattr(judge, "time", each_look_takes_2_s)
    code, out, apps, _ = run("__import__('time').sleep(1)", NEW)
    assert (code, out) == (1, "FAIL start: the old app was not ready in 60 s\n")
    assert (len(slept), set(slept), Spy.waits) == (30, {0.05}, [2.0, None] * 2)
    assert apps[0].returncode not in (None, 0)


def test_a_scratch_inside_localappdata_or_not_empty_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    made: list[object] = []
    monkeypatch.setattr(subprocess, "check_call", made.append)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "y" / ".." / "local"))
    (tmp_path / "full" / "left").mkdir(parents=True)
    flags = ["judge.py", "--old", "o", "--python", "p", "--scratch"]
    inside = str(tmp_path / "x" / ".." / "local" / "s")
    for argv in (flags[:1], [*flags, inside], [*flags, str(tmp_path / "full")]):
        monkeypatch.setattr(sys, "argv", argv)
        with pytest.raises(SystemExit) as done:
            runpy.run_path(judge.__file__, run_name="__main__")
        assert done.value.code == 2
    local = tmp_path / "local"
    under = f"--scratch {local / 's'} is under {local}"
    said = [under, f"--scratch {tmp_path / 'full'} is not empty"]
    assert (capsys.readouterr().out.splitlines(), made) == (said, [])
