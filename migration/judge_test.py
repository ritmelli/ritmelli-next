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

SHELF = Path(os.environ["LOCALAPPDATA"], "Ritmelli", "library", "library.json")
TITLES = {disc["id"]: disc["title"] for disc in json.loads(SHELF.read_text("utf-8"))}
SAVED = Path(sys.argv[-1], "queue.json")
DECK, QUEUE = [None, "idle"], json.loads(SAVED.read_text("utf-8")) if SAVED.exists() else []
VOLUME = [0.6]
SAID = []


class Door(BaseHTTPRequestHandler):
    def do_GET(self):
        SAID.append(len(SAID))
        if SAID[-1] and self.path == "/api/state":
            self.send_response(200)
            self.end_headers()
            seen = {"track": DECK[0] and {"title": DECK[0]}, "status": DECK[1]}
            seen |= {"queue": QUEUE, "vol": VOLUME[0]}
            self.wfile.write(json.dumps({**seen, "mock": SAID[-1] > 1}).encode())

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        said, status = {}, 200
        queued = [each for each in QUEUE if each["qid"] == body.get("qid")]
        if self.path == "/api/play" and 2 in SAID:
            DECK[:] = [TITLES[body["id"]], "playing"]
            said = {"por_cima": True} if body["por_cima"] else {}
        elif self.path == "/api/queue":
            QUEUE.append({"qid": os.urandom(4).hex(), "title": TITLES[body["id"]]})
            SAVED.write_text(json.dumps(QUEUE))
        elif self.path == "/api/queue/play" and queued:
            QUEUE.remove(queued[0])
            DECK[:] = [queued[0]["title"], "playing"]
        elif self.path == "/api/volume" and "vol" in body:
            VOLUME[0] = min(1.0, body["vol"])
        elif self.path == "/api/stop":
            DECK[:] = [None, "idle"]
        elif self.path == "/api/next" and QUEUE:
            DECK[:] = [QUEUE.pop(0)["title"], "playing"]
        else:
            status = 409
        self.send_response(status)
        self.end_headers()
        self.wfile.write(json.dumps(said).encode())


port = int(sys.argv[sys.argv.index("--port") + 1])
if port < 1024:
    sys.exit("a well-known port, and not one the OS gave as free")
server = ThreadingHTTPServer(("127.0.0.1", port), Door)
threading.Thread(target=server.serve_forever, daemon=True).start()
print("listening", flush=True)
sys.stdin.read()
"""
NEW = """
import json, os, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

Path(os.environ["LOCALAPPDATA"], "Ritmelli", "library", "library.json").read_text("utf-8")
SEED = json.loads(Path(sys.argv[-1]).read_text("utf-8"))
DECK = [SEED["playback"]["track"]["title"], "playing"]
QUEUE = SEED["queue"]["items"]
VOLUME = [0.6]
ASKED = []


class Door(BaseHTTPRequestHandler):
    def do_GET(self):
        ASKED.append(self.path)
        self.send_response(200 if len(ASKED) > 1 else 404)
        self.end_headers()
        if self.path == "/api/events":
            deck = {"track": DECK[0] and {"title": DECK[0]}, "status": DECK[1]}
            mix = {"volume": VOLUME[0]}
            said = json.dumps({"state": {"playback": deck, "queue": {"items": QUEUE}, "mix": mix}})
            self.wfile.write(f"event: caps\\ndata: {{}}\\n\\nevent: state\\ndata: {said}\\n\\n".encode())

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        queued = [each for each in QUEUE if each["qid"] == body.get("qid")]
        skip = self.path == "/api/command/skip" and DECK[0]
        play = self.path == "/api/command/play_queued" and queued
        volume = self.path == "/api/command/volume" and "level" in body
        self.send_response(200 if skip or play or volume else 409)
        self.end_headers()
        self.wfile.write(b"{}")
        if skip and QUEUE:
            DECK[:] = [QUEUE.pop(0)["title"], "playing"]
        elif skip:
            DECK[:] = [None, "idle"]
        elif play:
            QUEUE.remove(queued[0])
            DECK[:] = [queued[0]["title"], "playing"]
        elif volume:
            VOLUME[0] = min(1.0, body["level"])


server = ThreadingHTTPServer(("127.0.0.1", 0), Door)
threading.Thread(target=server.serve_forever, daemon=True).start()
print(json.dumps({"pc": f"http://127.0.0.1:{server.server_port}"}), flush=True)
sys.stdin.read()
sys.exit(0 if ASKED.count("/api/contract") == 2 else 4)
"""
SKIP = (judge.SCRIPTS / "skip.toml").read_text("utf-8").replace("hold_s = 1.0\n", "")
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
type Run = Callable[[str, str, dict[str, str]], Judged]


@pytest.fixture
def run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Run:
    def judged(old: str, new: str, scripts: dict[str, str]) -> Judged:
        apps: list[Spy] = []
        tones: list[list[Any]] = []
        files = {"old/server.py": old, "new.py": new}
        files |= {f"{name}.toml": text for name, text in scripts.items()}
        for where, text in files.items():
            (tmp_path / where).parent.mkdir(exist_ok=True)
            (tmp_path / where).write_text(text, "utf-8")

        def spy(*args: Any, **kwargs: Any) -> Spy:
            apps.append(Spy(*args, **kwargs))
            return apps[-1]

        def tone(command: list[Any], timeout: float) -> None:
            tones.append([*command, timeout])

        monkeypatch.setattr(subprocess, "Popen", spy)
        monkeypatch.setattr(subprocess, "check_call", tone)
        monkeypatch.setattr(Spy, "waits", [])
        monkeypatch.setattr(Door, "timeouts", [])
        monkeypatch.setattr(judge, "HTTPConnection", Door)
        new_app = [sys.executable, tmp_path / "new.py", *judge.NEW[1:]]
        monkeypatch.setattr(judge, "NEW", new_app)
        monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
        flags = ["--old", tmp_path / "old", "--python", sys.executable, "--scratch"]
        paths = [tmp_path / f"{name}.toml" for name in scripts]
        code = judge.main([str(each) for each in [*flags, tmp_path / "s", *paths]])
        return code, capsys.readouterr().out, apps, tones

    return judged


@pytest.mark.timeout(10)
def test_two_apps_that_agree_pass_and_each_exits_by_itself(
    run: Run, tmp_path: Path
) -> None:
    code, out, apps, tones = run(OLD, NEW, {"skip": SKIP})
    library = tmp_path / "s" / "Ritmelli" / "library"
    seed = tmp_path / "s" / "new" / "skip" / "seed.json"
    old, new = (cast(list[Any], app.args) for app in apps)
    flags = f"--mock --port {old[4]} --no-browser --so-local --stop-on-stdin-eof"
    shelf = [
        {"id": disc, "title": title, "duration": s, **BLANK}
        for disc, title, s in RECORDS
    ]
    assert (code, out, [app.returncode for app in apps]) == (0, "PASS skip\n", [0, 0])
    assert old[2:] == [*flags.split(), "--data-dir", tmp_path / "s" / "old" / "skip"]
    assert new[2:] == ["-m", "ritmelli.app", "--mock", "--seed", seed]
    assert set(Door.timeouts) == {10.0}
    lavfi = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i"]
    assert tones == [
        [*lavfi, f"sine=duration={s}", library / f"{disc}.wav", 30.0]
        for disc, _, s in RECORDS
    ]
    assert json.loads((library / "library.json").read_text("utf-8")) == [
        {**record, "file": f"{record['id']}.wav", "last_pos": 0} for record in shelf
    ]
    assert json.loads(seed.read_text("utf-8")) == {
        "library": {"shelf": shelf},
        "playback": {"track": {"ref": "shelf:r1", "title": "One"}, "status": "playing"},
        "queue": {
            "items": [{"qid": "q0", "ref": "shelf:r2", "title": "Two"}],
            "next_qid": 1,
        },
        "mix": {},
    }


@pytest.mark.timeout(10)
def test_a_difference_fails_with_both_values(run: Run) -> None:
    kept = NEW.replace('DECK[:] = [None, "idle"]', 'DECK[1] = "idle"')
    said = 'FAIL skip step 2: deck.title old=null new="Two"\n'
    assert run(OLD, kept, {"skip": SKIP})[:2] == (1, said)


@pytest.mark.timeout(10)
def test_a_start_the_old_app_plays_on_top_or_refuses_fails_at_step_0(run: Run) -> None:
    played = 'said = {"por_cima": True} if body["por_cima"] else {}'
    by_folder = 'said, status = ({"por_cima": True}, 200) if sys.argv[-1].endswith("top") else ({}, 404)'
    said = "the old app answered /api/play with"
    out = f"FAIL top step 0: {said} 200 {{'por_cima': True}}\nFAIL refused step 0: {said} 404 {{}}\n"
    scripts = {"top": SKIP, "refused": SKIP}
    assert run(OLD.replace(played, by_folder), NEW, scripts)[:2] == (1, out)


@pytest.mark.timeout(5)
def test_a_side_that_exits_fails(run: Run) -> None:
    said = "FAIL skip: the new app exited with 0\n"
    assert run(OLD, "print('no ports')", {"skip": SKIP})[:2] == (1, said)


@pytest.mark.timeout(5)
def test_a_side_that_never_answers_fails_and_is_killed_after_2_s(
    run: Run, monkeypatch: pytest.MonkeyPatch
) -> None:
    slept: list[float] = []
    each_look_takes_2_s = SimpleNamespace(
        sleep=slept.append, monotonic=lambda: 2.0 * len(slept)
    )
    monkeypatch.setattr(judge, "time", each_look_takes_2_s)
    code, out, apps, _ = run("__import__('time').sleep(1)", NEW, {"skip": SKIP})
    assert (code, out) == (1, "FAIL skip: the old app was not ready in 60 s\n")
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
