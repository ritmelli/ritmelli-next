import asyncio
import contextlib
import logging
import secrets
import sys
import threading
import webbrowser
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import NamedTuple, TextIO, cast

from aiohttp import web

import ritmelli.features
from ritmelli.features.queue.state import QueueState
from ritmelli.features.voice.ops.options import options
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Effect, State
from ritmelli.kernel.command import discover
from ritmelli.kernel.contract import contract
from ritmelli.kernel.effect import Executor, executors
from ritmelli.kernel.keeper import Keeper
from ritmelli.machine import single_instance
from ritmelli.ports.window import run as window
from ritmelli.storage.legacy import folder
from ritmelli.transports.http_local import app
from ritmelli.transports.phone import by_address
from ritmelli.transports.screen import PAGE

UNKNOWN = 2
PORT = 8799
INSTANCE = r"Local\Ritmelli-8799"
HOST = "127.0.0.1"
RUN = ("ritmelli.ports",)
MEMORY = ("ritmelli.audio", "ritmelli.storage", "ritmelli.sources")


class Served(NamedTuple):
    port: int
    hosts: set[str]
    runner: web.AppRunner
    loop: asyncio.AbstractEventLoop
    close: Callable[[], None]


def mixed_executors() -> dict[type[Effect], Executor]:
    return {**executors("mock", MEMORY), **executors("run", RUN)}


async def _opened(runner: web.AppRunner, port: int, /) -> int:
    await runner.setup()
    site = web.TCPSite(runner, HOST, port)
    await site.start()
    return site.port


async def _closed(runner: web.AppRunner, closing: asyncio.Future[None], /) -> None:
    await closing
    await runner.cleanup()


def served(port: int, /) -> Served:
    registry = discover(ritmelli.features)
    seeded = QueueState(seed=secrets.randbits(63))
    state = State().put(seeded).put(VoiceState(effects=options()))
    keeper = Keeper(registry, mixed_executors(), state)
    hosts: set[str] = set()
    made = app(keeper, contract(registry), by_address(keeper), hosts)
    runner = web.AppRunner(made, shutdown_timeout=2.0)
    loop = asyncio.new_event_loop()
    given = loop.run_until_complete(_opened(runner, port))
    hosts.update({f"{HOST}:{given}", f"localhost:{given}"})
    closing: asyncio.Future[None] = loop.create_future()
    serving = _closed(runner, closing)
    thread = threading.Thread(
        target=loop.run_until_complete, args=(serving,), daemon=True
    )
    keeper.start()
    thread.start()

    def close() -> None:
        loop.call_soon_threadsafe(closing.set_result, None)
        thread.join()
        loop.close()
        keeper.stop()

    return Served(given, hosts, runner, loop, close)


def _logged(logs: Path, /) -> None:
    logs.mkdir(parents=True, exist_ok=True)
    for name, stream in (("run.log", "stdout"), ("run.err", "stderr")):
        file = logs / name
        with contextlib.suppress(OSError):
            file.replace(file.with_name(f"{file.stem}.previous{file.suffix}"))
        setattr(sys, stream, file.open("w", encoding="utf-8", buffering=1))
    for handler in logging.getLogger("pywebview").handlers:
        cast(logging.StreamHandler[TextIO], handler).setStream(sys.stderr)


def main(args: Sequence[str]) -> int:
    if args:
        print("--run takes no argument", file=sys.stderr)
        return UNKNOWN
    if single_instance.claim(INSTANCE) is None:
        if not single_instance.bring_forward(PORT):
            webbrowser.open(f"http://{HOST}:{PORT}{PAGE}")
        return 0
    if sys.__stdout__ is None:
        _logged(folder.found(folder.base()) / "logs")
    print(
        "in memory:",
        ", ".join(name.rpartition(".")[2] for name in MEMORY),
        flush=True,
    )
    running = served(PORT)
    try:
        window.show(f"http://{HOST}:{running.port}{PAGE}", "Ritmelli")
    finally:
        running.close()
    return 0
