import asyncio
import json
import logging
import os
import secrets
import sys
import threading
import webbrowser
from http.client import HTTPConnection, HTTPResponse
from pathlib import Path
from queue import SimpleQueue
from typing import Any
from urllib.parse import urlsplit

import pytest
from aiohttp import web

from ritmelli.kernel.effect import EFFECT_PACKAGES, executors
from ritmelli.kernel.keeper import Keeper
from ritmelli.machine import single_instance
from ritmelli.ports.window import run as window
from ritmelli.sources import children
from ritmelli.storage.legacy import folder
from ritmelli.transports import run

MEMORY_LINE = "in memory: audio\n"


def asked(address: str, method: str, path: str) -> HTTPResponse:
    connection = HTTPConnection(address, timeout=1)
    connection.request(method, path)
    return connection.getresponse()


def heard(events: HTTPResponse) -> Any:
    events.readline()
    said = json.loads(events.readline().removeprefix(b"data: "))
    events.readline()
    return said


def cold(_name: str, /) -> None:
    pass


@pytest.fixture
def first(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> list[object]:
    done: list[object] = []

    def claim(name: str, /) -> str:
        return name

    def bring_forward(port: int, /) -> bool:
        raise AssertionError(f"the first app asked port {port} for a window")

    def show(url: str, title: str, data_folder: Path, /) -> None:
        done.append((urlsplit(url).path, title, data_folder))

    monkeypatch.setattr(folder, "base", lambda: tmp_path)
    monkeypatch.setattr(children, "warm", cold)
    monkeypatch.setattr(run, "PORT", 0)
    monkeypatch.setattr(single_instance, "claim", claim)
    monkeypatch.setattr(single_instance, "bring_forward", bring_forward)
    monkeypatch.setattr(webbrowser, "open", done.append)
    monkeypatch.setattr(window, "show", show)
    monkeypatch.setattr(run, "home_address", lambda: None)
    return done


def test_the_assembly_on_port_0_serves_127_0_0_1_only_and_ends_its_streams_and_threads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def randbits(bits: int, /) -> int:
        return 2**bits - 1

    monkeypatch.setattr(secrets, "randbits", randbits)
    monkeypatch.setattr(folder, "base", lambda: tmp_path)
    monkeypatch.setattr(children, "warm", cold)
    before = set(threading.enumerate())
    running = run.served(0)
    started = set(threading.enumerate()) - before
    ours = {each for each in started if not isinstance(each, threading.Timer)}
    try:
        address = f"127.0.0.1:{running.port}"
        contract = asked(address, "GET", "/api/contract")
        events = asked(address, "GET", "/api/events")
        caps, now = heard(events), heard(events)
        listening = running.runner.addresses
    finally:
        running.close()
    assert (contract.status, listening) == (200, [("127.0.0.1", running.port)])
    assert running.hosts == {address, f"localhost:{running.port}"}
    assert (caps["role"], now["state"]["queue"]["seed"]) == ("pc", 2**63 - 1)
    assert len(now["state"]["voice"]["effects"]) == 12
    closed = heard(events)["state"]["window"]["closing"]
    assert (closed, events.read(), running.loop.is_closed()) == (True, b"", True)
    assert {(thread.daemon, thread.is_alive()) for thread in ours} == {(True, False)}


def test_the_ports_storage_and_sources_run_for_real_and_audio_in_memory() -> None:
    mixed = run.mixed_executors()
    modes = {
        (effect.__module__.split(".")[1], each.run.__module__.rpartition(".")[2])
        for effect, each in mixed.items()
    }
    assert mixed.keys() == executors("mock", EFFECT_PACKAGES).keys()
    assert modes == {
        ("audio", "mock"),
        ("storage", "run"),
        ("sources", "run"),
        ("ports", "run"),
    }


@pytest.mark.parametrize(("forward", "pages"), [(False, 1), (True, 0)])
def test_a_second_app_brings_the_first_forward_or_opens_its_page(
    forward: bool, pages: int, first: list[object], monkeypatch: pytest.MonkeyPatch
) -> None:
    def claim(_name: str, /) -> None:
        pass

    def bring_forward(_port: int, /) -> bool:
        return forward

    monkeypatch.setattr(single_instance, "claim", claim)
    monkeypatch.setattr(single_instance, "bring_forward", bring_forward)
    assert run.main([]) == 0
    assert first == ["http://127.0.0.1:0/t/ritmelli/"] * pages


def test_a_shutdown_reply_is_written_whole_before_the_keeper_stops(
    tmp_path: Path, first: list[object], monkeypatch: pytest.MonkeyPatch
) -> None:
    output = tmp_path / "output"
    happened: list[str] = []
    waited: list[float | None] = []
    stopping = asyncio.Event()
    replies: SimpleQueue[tuple[int, Any]] = SimpleQueue()
    real_app, real_stop, real_shutdown = run.app, Keeper.stop, web.Server.shutdown

    def held_app(*given: Any) -> web.Application:
        made = real_app(*given)

        async def held(_request: web.Request, _response: web.StreamResponse) -> None:
            await stopping.wait()
            happened.append("replied")

        made.on_response_prepare.append(held)
        return made

    async def shutdown(server: web.Server, timeout: float | None = None) -> None:
        waited.append(timeout)
        stopping.set()
        await real_shutdown(server, timeout)

    def stop(keeper: Keeper) -> None:
        happened.append("stopped")
        real_stop(keeper)

    def shut_down(address: str) -> None:
        reply = asked(address, "POST", "/api/command/shutdown")
        replies.put((reply.status, json.loads(reply.read())))

    def show(url: str, title: str, data_folder: Path, /) -> None:
        first.append(
            (urlsplit(url).path, title, data_folder, output.read_text("utf-8"))
        )
        threading.Thread(target=shut_down, args=(urlsplit(url).netloc,)).start()
        window.close_asked.wait(1)

    monkeypatch.setattr(run, "app", held_app)
    monkeypatch.setattr(web.Server, "shutdown", shutdown)
    monkeypatch.setattr(Keeper, "stop", stop)
    monkeypatch.setattr(window, "show", show)
    monkeypatch.setattr(window, "close_asked", threading.Event())
    with output.open("w", encoding="utf-8") as piped:
        monkeypatch.setattr(sys, "stdout", piped)
        assert run.main([]) == 0
    reply = replies.get(timeout=1)
    assert reply == (200, {"ok": True, "rev": 1, "data": None})
    assert (happened, waited, first) == (
        ["replied", "stopped"],
        [2.0],
        [("/t/ritmelli/", "Ritmelli", tmp_path / "Ritmelli", MEMORY_LINE)],
    )


def test_with_no_console_the_output_and_the_errors_go_to_the_logs_of_the_data_folder(
    tmp_path: Path, first: list[object], monkeypatch: pytest.MonkeyPatch
) -> None:
    logs = tmp_path / "Ritmelli" / "logs"
    written: list[str] = []
    pywebview = logging.getLogger("pywebview")
    monkeypatch.setattr(sys, "__stdout__", None)
    for _ in range(2):
        with open(os.devnull, "w") as swapped_by_pywebview:
            monkeypatch.setattr(sys, "stdout", swapped_by_pywebview)
            monkeypatch.setattr(sys, "stderr", swapped_by_pywebview)
            monkeypatch.setattr(pywebview.handlers[0], "stream", swapped_by_pywebview)
            assert run.main([]) == 0
        pywebview.warning("no WebView2")
        print("→", file=sys.stderr)
        written.append((logs / "run.log").read_text("utf-8"))
        written.append((logs / "run.err").read_text("utf-8"))
        sys.stdout.close()
        sys.stderr.close()
    assert written == [MEMORY_LINE, "[pywebview] no WebView2\n→\n"] * 2
    assert (logs / "run.previous.log").read_text("utf-8") == MEMORY_LINE
    assert sorted(path.name for path in logs.iterdir()) == [
        "run.err",
        "run.log",
        "run.previous.err",
        "run.previous.log",
    ]
