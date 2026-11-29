import json
from pathlib import Path

import pytest
from aiohttp import web

from ritmelli.kernel import Role
from ritmelli.transports.http_local import REMOTE
from ritmelli.transports.http_local_test import Client, pc, planted, said, served

EVIL = "http://evil.example"


def test_a_host_that_is_not_the_apps_is_refused_before_the_route(
    request: pytest.FixtureRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def talk(client: Client) -> list[tuple[int, str]]:
        host = {"Host": "evil.example"}
        return [
            await said(client, "POST", "/api/command/set", json={"n": 1}, headers=host),
            await said(client, "GET", "/api/contract", headers=host),
        ]

    replies = served(planted(request, tmp_path, monkeypatch), pc, talk)
    assert replies == [(403, "host not allowed"), (403, "host not allowed")]


def test_a_write_from_another_origin_is_refused_and_a_read_is_not(
    request: pytest.FixtureRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def talk(client: Client) -> list[tuple[int, str]]:
        own = f"http://{client.host}:{client.port}"
        writes = [
            await said(client, "POST", "/api/command/set", json={"n": 1}, headers=o)
            for o in ({"Origin": EVIL}, {"Origin": own})
        ]
        reads = [
            await said(client, method, "/api/contract", headers={"Origin": EVIL})
            for method in ("GET", "HEAD", "OPTIONS")
        ]
        return writes + reads

    replies = served(planted(request, tmp_path, monkeypatch), pc, talk)
    assert replies[0] == (403, "origin not allowed")
    assert [status for status, _ in replies] == [403, 200, 200, 200, 405]


def test_a_remote_header_that_role_of_does_not_take_is_401_and_never_the_pc(
    request: pytest.FixtureRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def by_token(asked: web.Request, /) -> Role:
        return Role.REMOTE if asked.headers.get(REMOTE) == "good" else Role.PC

    async def talk(client: Client) -> list[tuple[int, str]]:
        return [
            await said(client, "POST", "/api/command/set", json={"n": 1}, headers=h)
            for h in ({}, {REMOTE: "bad"}, {REMOTE: ""}, {REMOTE: "good"})
        ]

    replies = served(planted(request, tmp_path, monkeypatch), by_token, talk)
    keys = [json.loads(text).get("error", {}).get("key") for _, text in replies]
    assert json.loads(replies[1][1]) == {
        "ok": False,
        "rev": 1,
        "error": {
            "key": "kernel.bad_token",
            "params": {},
            "text": "The remote token is not valid.",
        },
    }
    assert list(zip([status for status, _ in replies], keys, strict=True)) == [
        (200, None),
        (401, "kernel.bad_token"),
        (401, "kernel.bad_token"),
        (403, "kernel.not_allowed"),
    ]
