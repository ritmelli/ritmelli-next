import itertools
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

import prove
import pytest

APP = "import sys; print(sys.argv[1], flush=True); sys.stdin.read()"
SCRIPT = '[[step]]\nstate = {"mix.volume" = 0.5}\n'
FAILED = "FAIL volume.proof.toml step 1: mix.volume 0.2 does not match 0.5"
EVENT = b"event: state\n"


def states(*volumes: float) -> bytes:
    seen = [json.dumps({"state": {"mix": {"volume": volume}}}) for volume in volumes]
    return "".join(f"event: state\ndata: {each}\n\n" for each in seen).encode()


def proved(tmp_path: Path, writes: list[tuple[float, bytes]], late: float = 0.0) -> int:
    class Events(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            time.sleep(late)
            self.send_response(200)
            self.end_headers()
            if self.path == "/api/contract":
                self.wfile.write(b'{"commands": {}}')
                return
            for wait, sent in writes:
                time.sleep(wait)
                self.wfile.write(sent)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Events)
    threading.Thread(target=server.serve_forever, args=(0.01,)).start()
    (tmp_path / "mix").mkdir()
    (tmp_path / "mix" / "volume.proof.toml").write_text(SCRIPT, "utf-8")
    ports = json.dumps({"pc": f"http://127.0.0.1:{server.server_port}"})
    app = [sys.executable, "-c", APP, ports]
    try:
        return prove.main(["--scripts", str(tmp_path), *app])
    finally:
        server.shutdown()
        server.server_close()


@pytest.mark.timeout(5)
def test_a_state_that_matches_after_one_that_does_not_passes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert proved(tmp_path, [(0.0, states(0.2)), (0.2, states(0.5, 0.2))]) == 0
    assert capsys.readouterr().out.splitlines() == ["PASS volume.proof.toml step 1"]


@pytest.mark.timeout(5)
def test_a_state_whose_data_line_comes_after_the_deadline_fails_with_the_last_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(prove, "SETTLE", 0.6)
    split = [(0.25, states(0.2) + EVENT), (0.45, states(0.5).removeprefix(EVENT))]
    assert proved(tmp_path, split) == 1
    assert capsys.readouterr().out.splitlines() == [FAILED]


@pytest.mark.timeout(5)
def test_a_stream_that_ends_before_its_state_matches_fails_at_once(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert proved(tmp_path, [(0.0, states(0.2))]) == 1
    assert capsys.readouterr().out.splitlines() == [FAILED]


@pytest.mark.timeout(5)
def test_a_state_seen_when_2_s_are_over_on_the_monotonic_clock_does_not_count(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    clock = itertools.chain([0.0, 0.0], itertools.repeat(2.0))
    monkeypatch.setattr(prove, "time", SimpleNamespace(monotonic=clock.__next__))
    assert proved(tmp_path, [(0.0, states(0.5))]) == 1
    assert capsys.readouterr().out.splitlines() == [
        "FAIL volume.proof.toml step 1: no state"
    ]


@pytest.mark.timeout(10)
def test_a_stream_that_holds_its_headers_past_the_deadline_times_out(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(prove, "SETTLE", 0.3)
    assert proved(tmp_path, [], late=0.6) == 1
    assert capsys.readouterr().out.splitlines() == [
        "FAIL volume.proof.toml step 1: timed out"
    ]
