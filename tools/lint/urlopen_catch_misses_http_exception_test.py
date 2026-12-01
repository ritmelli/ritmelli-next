import ast
from pathlib import Path

import pytest
import urlopen_catch_misses_http_exception as rule

OCCURRENCES = {
    "#232": (
        19,
        24,
        """\
def post(effect: Post, emit: Emit, /) -> None:
    request = urllib.request.Request(effect.url, data=effect.body, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT, context=tls()) as reply:
            status: int = reply.status
    except OSError as error:
        emit(PostFailed(effect, str(error)))
    else:
        emit(Posted(effect, status))
""",
        ("except OSError", "except (OSError, http.client.HTTPException)"),
    ),
    "#472": (
        37,
        42,
        """\
def bring_forward(port: int, /) -> bool:
    ctypes.WinDLL("user32").AllowSetForegroundWindow(ASFW_ANY)
    end = time.monotonic() + WAIT
    while left := max(end - time.monotonic(), 0):
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=left)
        with contextlib.suppress(OSError), contextlib.closing(connection):
            connection.request("POST", "/api/command/focus_window", body=b"{}")
            if connection.getresponse().status == 200:
                return True
        time.sleep(STEP)
    return False
""",
        ("suppress(OSError)", "suppress(OSError, http.client.HTTPException)"),
    ),
}
CONNECTIONS = """\
try:
    door = http.client.HTTPConnection(host, port, timeout=1)
except ValueError:
    door = None
try:
    door = HTTPSConnection(host, port, timeout=1)
except OSError:
    door = None
try:
    commands = json.loads(door.getresponse().read())["commands"]
except Exception as error:
    lines.append(f"FAIL every command: {error}")
"""
AROUND_NO_HTTP_CALL = """\
try:
    reply = door.getresponse()
finally:
    door.close()
try:
    chosen = address.stream_options(address.breaker < address.TRIP)
except RuntimeError:
    chosen = address.stream_options(False)
with lock:
    reply = door.getresponse()
"""


def flagged(source: str, start: int = 1) -> list[int]:
    padded = "\n" * (start - 1) + source
    found = rule.check(Path("src/a.py"), ast.parse(padded), padded)
    return [line for line, _ in found]


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence_and_passes_it_with_http_exception(pr: str) -> None:
    start, line, source, (narrow, wide) = OCCURRENCES[pr]
    fixed = source.replace(narrow, wide)
    assert (flagged(source, start), flagged(fixed, start)) == ([line], [])


def test_each_connection_counts_and_exception_names_the_error() -> None:
    assert flagged(CONNECTIONS) == [3, 7]


def test_a_try_with_no_handler_or_no_http_call_and_a_plain_with_pass() -> None:
    assert flagged(AROUND_NO_HTTP_CALL) == []
