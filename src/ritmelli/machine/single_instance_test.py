import ctypes
import http.client
import http.server
import secrets
import sys
import threading
from typing import ClassVar
from unittest import mock

import pytest

from ritmelli.machine import single_instance

HANDLE = 500
NAME = r"Local\ritmelli-test"
FOCUS = ("/api/command/focus_window", b"{}")
GARBAGE = 1
UPTIME = 124.002


class Opening(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    answers: ClassVar[list[int]] = []
    asked: ClassVar[list[tuple[str, bytes]]] = []

    def do_POST(self) -> None:
        body = self.rfile.read(int(self.headers["Content-Length"]))
        Opening.asked.append((self.path, body))
        status = Opening.answers.pop(0)
        if status == GARBAGE:
            self.wfile.write(b"garbage\r\n")
            self.close_connection = True
            return
        self.send_response(status)
        self.send_header("Content-Length", "0")
        self.end_headers()


SERVER = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Opening)
threading.Thread(target=SERVER.serve_forever, daemon=True).start()


@pytest.fixture
def dll(monkeypatch: pytest.MonkeyPatch) -> mock.Mock:
    loaded = mock.Mock()
    monkeypatch.setattr(ctypes, "WinDLL", loaded, raising=False)
    return loaded


def claimed(
    dll: mock.Mock, monkeypatch: pytest.MonkeyPatch, handle: int, error: int
) -> single_instance.Claim | None:
    dll.return_value.CreateMutexW.return_value = handle
    monkeypatch.setattr(ctypes, "get_last_error", lambda: error, raising=False)
    monkeypatch.setattr(ctypes, "WinError", OSError, raising=False)
    return single_instance.claim(NAME)


def closed(dll: mock.Mock) -> list[int]:
    return [call.args[0].value for call in dll.return_value.CloseHandle.call_args_list]


def test_the_first_claim_holds_the_lock_and_lets_it_go_once(
    dll: mock.Mock, monkeypatch: pytest.MonkeyPatch
) -> None:
    held = claimed(dll, monkeypatch, HANDLE, 0)
    assert held is not None and closed(dll) == []
    held.release()
    held.release()
    mutex = dll.return_value.CreateMutexW
    assert dll.call_args_list == [mock.call("kernel32", use_last_error=True)]
    assert mutex.restype is ctypes.c_void_p
    assert mutex.call_args_list == [mock.call(None, False, NAME)]
    assert closed(dll) == [HANDLE]


def test_a_lock_held_elsewhere_gives_none_and_closes_the_handle_it_got(
    dll: mock.Mock, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert claimed(dll, monkeypatch, HANDLE, 183) is None
    assert closed(dll) == [HANDLE]


def test_no_handle_raises_the_error_windows_gave(
    dll: mock.Mock, monkeypatch: pytest.MonkeyPatch
) -> None:
    with pytest.raises(OSError) as raised:
        claimed(dll, monkeypatch, 0, 5)
    assert raised.value.args == (5,)


@pytest.mark.skipif(sys.platform != "win32", reason="a Windows mutex")
def test_a_real_lock_of_a_drawn_name_is_held_once_until_it_is_released() -> None:
    name = rf"Local\ritmelli-test-{secrets.token_hex(8)}"
    first = single_instance.claim(name)
    assert first is not None
    assert single_instance.claim(name) is None
    first.release()
    third = single_instance.claim(name)
    assert third is not None
    third.release()


def test_an_app_still_opening_is_asked_again_until_its_window_comes(
    dll: mock.Mock, monkeypatch: pytest.MonkeyPatch
) -> None:
    made: list[http.client.HTTPConnection] = []
    clock = [UPTIME]

    class Watched(http.client.HTTPConnection):
        def __init__(self, host: str, port: int, timeout: float) -> None:
            super().__init__(host, port, timeout=timeout)
            made.append(self)

        def connect(self) -> None:
            if len(made) == 1:
                raise ConnectionRefusedError
            super().connect()

    def slept(seconds: float) -> None:
        clock.append(clock[-1] + seconds)

    monkeypatch.setattr(http.client, "HTTPConnection", Watched)
    monkeypatch.setattr(single_instance.time, "monotonic", lambda: clock[-1])
    monkeypatch.setattr(single_instance.time, "sleep", slept)
    Opening.answers[:] = [GARBAGE, 503, 200]
    Opening.asked.clear()
    assert single_instance.bring_forward(SERVER.server_port) is True
    assert dll.call_args_list == [mock.call("user32")]
    assert dll.return_value.AllowSetForegroundWindow.call_args_list == [mock.call(-1)]
    assert Opening.asked == [FOCUS] * 3
    assert [each.timeout for each in made] == pytest.approx([4.0, 3.5, 3.0, 2.5])
    assert [each.sock for each in made] == [None] * 4


def test_an_app_that_answers_without_its_window_gives_false(
    dll: mock.Mock, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(single_instance, "WAIT", 0.1)
    Opening.answers[:] = [501]
    assert single_instance.bring_forward(SERVER.server_port) is False
