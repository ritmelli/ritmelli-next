import asyncio
import json
import secrets
import sys
from collections.abc import Sequence
from functools import partial
from pathlib import Path
from typing import Any

from aiohttp import web

import ritmelli.features
from ritmelli.kernel import Rejected, Role, State, message
from ritmelli.kernel.codec import Json, decode
from ritmelli.kernel.command import Registry, discover
from ritmelli.kernel.contract import contract
from ritmelli.kernel.effect import EFFECT_PACKAGES, executors
from ritmelli.kernel.keeper import Keeper
from ritmelli.transports.http_local import REMOTE, app
from ritmelli.transports.phone import by_cookie

UNKNOWN = 2
HOST = "127.0.0.1"


def _seeded(registry: Registry, file: str, /) -> State:
    kinds = {kind.__module__.split(".")[2]: kind for kind in registry.slices}
    state = State()
    seed: Json = json.loads(Path(file).read_text("utf-8"))
    if not isinstance(seed, dict):
        raise ValueError("it is not a JSON object")
    for feature, fields in seed.items():
        if feature not in kinds:
            raise ValueError(f"no feature named {feature} has a slice")
        if not isinstance(fields, dict):
            raise ValueError(f"{feature}: it is not a JSON object")
        part = decode(kinds[feature], fields)
        if isinstance(part, Rejected):
            said = message("ritmelli.kernel", part.key, **part.params)
            raise ValueError(f"{feature}: {said.text}")
        state = state.put(part)
    return state


def _pc_or_remote(token: str, request: web.Request, /) -> Role:
    given = request.headers.get(REMOTE, "").encode()
    return Role.REMOTE if secrets.compare_digest(given, token.encode()) else Role.PC


def _phone(_: web.Request, /) -> Role:
    return Role.PHONE


async def _serve(keeper: Keeper, built: dict[str, Any], /) -> None:
    token = secrets.token_urlsafe(32)
    hosts: set[str] = set()
    ports: dict[str, str] = {}
    runners: list[web.AppRunner] = []
    for role, role_of in (
        (Role.PC, partial(_pc_or_remote, token)),
        (Role.PHONE, _phone),
        (Role.PUBLIC, by_cookie(keeper)),
    ):
        runner = web.AppRunner(app(keeper, built, role_of, hosts))
        await runner.setup()
        site = web.TCPSite(runner, HOST, 0)
        await site.start()
        hosts.add(f"{HOST}:{site.port}")
        ports[role.value] = f"http://{HOST}:{site.port}"
        runners.append(runner)
    print(json.dumps({**ports, "remote": token}), flush=True)
    await asyncio.to_thread(sys.stdin.read)
    for runner in runners:
        await runner.cleanup()


def main(args: Sequence[str]) -> int:
    registry = discover(ritmelli.features)
    match list(args):
        case []:
            state = State()
        case ["--seed", file]:
            try:
                state = _seeded(registry, file)
            except (OSError, ValueError) as error:
                print(f"bad seed: {error}", file=sys.stderr)
                return UNKNOWN
        case _:
            return UNKNOWN
    keeper = Keeper(registry, executors("mock", EFFECT_PACKAGES), state)
    keeper.start()
    asyncio.run(_serve(keeper, contract(registry)))
    keeper.stop()
    return 0
