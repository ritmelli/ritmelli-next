import json
import mmap
import sys
import uuid
from pathlib import Path
from queue import SimpleQueue

import numpy as np
import pytest

import ritmelli
from ritmelli.audio.ring import Layout
from ritmelli.ports.process.child import open_child
from ritmelli.ports.process.run import run
from ritmelli.ports.voice_changer import child
from ritmelli.ports.voice_changer.child_serve_test import LAYOUT

WAIT_S = 15
NOT_ONNX = (
    "import sys, ritmelli.app, ritmelli.transports.run as run;"
    " run.mixed_executors(); print('onnxruntime' in sys.modules)"
)
windows = pytest.mark.skipif(sys.platform != "win32", reason="Windows processes")
pytestmark = [windows, pytest.mark.timeout(2 * WAIT_S)]


@pytest.fixture(autouse=True)
def source(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PYTHONPATH", str(Path(ritmelli.__file__).parents[1]))


def ran(voice: Path, layout: Path) -> tuple[int | None, list[str | None]]:
    paths = {"voice_engine": voice / "engine", "voice": voice, "layout": layout}
    asked = json.dumps({"speaker_hz": None} | {k: str(v) for k, v in paths.items()})
    argv = [sys.executable, "-m", "ritmelli.app", "--voice-changer", asked]
    lines = SimpleQueue[str | None]()
    started = open_child(argv, lines.put, print, None)
    code = started.wait(WAIT_S)
    started.kill()
    return code, list(iter(lambda: lines.get(timeout=WAIT_S), None))


def test_a_voice_with_no_voice_pitch_says_error_voice(tmp_path: Path) -> None:
    (tmp_path / "voz.json").write_text("[]", "utf-8")
    said = "error voice no voz.json with the tom_hz of a voice pitch"
    assert ran(tmp_path, tmp_path) == (2, [said])


def test_a_ring_and_no_voice_engine_say_error_engine(tmp_path: Path) -> None:
    (tmp_path / "voz.json").write_text('{"tom_hz": 220}', "utf-8")
    data = json.loads(LAYOUT.read_text("utf-8"))
    data["map"] = f"Local\\RitmelliTestVoice-{uuid.uuid4().hex}"
    layout = tmp_path / "ring.layout.json"
    layout.write_text(json.dumps(data), "utf-8")
    parsed = Layout.parse(layout.read_text("utf-8"))
    assert child.opened_ring(parsed) is None
    with mmap.mmap(-1, parsed.size, tagname=parsed.map) as made:
        record = np.frombuffer(made, np.uint8).view(parsed.ring)
        record["magia"], record["versao"] = parsed.magic, parsed.version
        done = ran(tmp_path, layout)
        voice_track_on = int(record["pista_ligada"][0])
        del record
    meta = repr(str(tmp_path / "engine" / "meta.json"))
    out = f"error engine FileNotFoundError: [Errno 2] No such file or directory: {meta}"
    assert (done, voice_track_on) == ((2, [out]), 0)


def test_the_run_mode_loads_its_executors_without_onnx_runtime() -> None:
    assert run([sys.executable, "-B", "-c", NOT_ONNX], WAIT_S) == (0, "False\n")
