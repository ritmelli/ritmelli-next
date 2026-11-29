import asyncio
import json
from collections.abc import Callable, Container
from typing import Any

from aiohttp import web
from aiohttp.typedefs import Handler, Middleware

from ritmelli.kernel import Role
from ritmelli.kernel.codec import Json, encode
from ritmelli.kernel.keeper import Keeper
from ritmelli.kernel.message import Message, message

REMOTE = "X-Ritmelli-Remote"
REQUEST_ID = "X-Ritmelli-Id"
READS = ("GET", "HEAD", "OPTIONS")
STATUS = {
    "kernel.bad_body": 400,
    "kernel.bad_argument": 400,
    "kernel.bad_token": 401,
    "kernel.not_allowed": 403,
    "kernel.unknown_command": 404,
    "kernel.effect_failed": 500,
    "kernel.defect": 500,
    "kernel.not_implemented": 501,
    "kernel.timeout": 504,
}
REFUSED = 409
ROLE = web.RequestKey("role", Role)

type RoleOf = Callable[[web.Request], Role]


def _replied(rev: int, result: object, error: Message | None) -> web.Response:
    if error is None:
        status, said = 200, {"ok": True, "rev": rev, "data": result}
    else:
        status = STATUS.get(error.key, REFUSED)
        said = {"ok": False, "rev": rev, "error": error}
    text = encode(said)
    return web.Response(text=text, status=status, content_type="application/json")


def _refused(keeper: Keeper, key: str, /) -> web.Response:
    return _replied(keeper.snapshot().rev, None, message("ritmelli.kernel", key))


def _guard(keeper: Keeper, role_of: RoleOf, hosts: Container[str], /) -> Middleware:
    @web.middleware
    async def guard(request: web.Request, handler: Handler) -> web.StreamResponse:
        if request.host not in hosts:
            return web.Response(status=403, text="host not allowed")
        origin = request.headers.get("Origin")
        if request.method not in READS and origin:
            if origin.split("://", 1)[-1] not in hosts:
                return web.Response(status=403, text="origin not allowed")
        role = role_of(request)
        if REMOTE in request.headers and role is not Role.REMOTE:
            return _refused(keeper, "kernel.bad_token")
        request[ROLE] = role
        return await handler(request)

    return guard


def app(
    keeper: Keeper, contract: dict[str, Any], role_of: RoleOf, hosts: Container[str], /
) -> web.Application:
    async def command(request: web.Request) -> web.Response:
        try:
            args: Json = json.loads(await request.text() or "{}")
        except ValueError:
            return _refused(keeper, "kernel.bad_body")
        if not isinstance(args, dict):
            return _refused(keeper, "kernel.bad_body")
        name, role = request.match_info["name"], request[ROLE]
        asked = keeper.submit(name, args, role, request.headers.get(REQUEST_ID, ""))
        return _replied(*await asyncio.wrap_future(asked))

    async def served(_: web.Request) -> web.Response:
        return web.json_response(contract)

    made = web.Application(middlewares=[_guard(keeper, role_of, hosts)])
    made.router.add_post("/api/command/{name}", command)
    made.router.add_get("/api/contract", served)
    return made
