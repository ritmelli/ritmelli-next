import io
import subprocess
import sys
import threading
from collections.abc import Sequence

import pytest

from ritmelli.ports.process.child import open_child, spawn

EVERY_BYTE = "import sys; sys.stdout.buffer.write(bytes(range(256)))"
HOLD = "import os; os.write(1, b'up'); os.read(0, 1)"
OPENED = {"win32": (0x08000000, 0x80), "linux": (0, None)}
on_windows = pytest.mark.skipif(sys.platform != "win32", reason="Windows flags")


def test_the_output_comes_whole_as_the_bytes_the_child_wrote() -> None:
    child = spawn([sys.executable, "-c", EVERY_BYTE])
    assert child.stdout.read() == bytes(range(256))
    assert child.wait(1.0) == 0


def test_kill_during_a_read_makes_the_read_return() -> None:
    child = spawn([sys.executable, "-c", HOLD])
    assert child.stdout.read(2) == b"up"
    threading.Timer(0.1, child.kill).start()
    assert child.stdout.read() == b""
    assert isinstance(child.wait(1.0), int)


@pytest.mark.parametrize("platform", [pytest.param("win32", marks=on_windows), "linux"])
def test_spawn_opens_as_open_child_with_no_stderr(
    platform: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    opened: list[dict[str, object]] = []

    class Popen:
        pid = 7
        stdin = stdout = stderr = io.BytesIO()

        def __init__(self, argv: Sequence[str], **options: object) -> None:
            opened.append(options)

        def wait(self, timeout: float | None) -> int:
            return 0

    monkeypatch.setattr(sys, "platform", platform)
    monkeypatch.setattr(subprocess, "Popen", Popen)
    spawn([sys.executable])
    open_child([sys.executable], lambda _: None, lambda _: None, None)
    flags = [
        (options["creationflags"], getattr(options["startupinfo"], "dwFlags", None))
        for options in opened
    ]
    assert flags == [OPENED[platform]] * 2
    assert [options["stderr"] for options in opened] == [
        subprocess.DEVNULL,
        subprocess.PIPE,
    ]
