import asyncio
from typing import Any

import pytest
from aiohttp import web

from ritmelli.audio.core.meters import Meter
from ritmelli.kernel import Role
from ritmelli.transports import http_local
from ritmelli.transports.events_test import EVENTS, heard, planted, volume
from ritmelli.transports.http_local import Newest
from ritmelli.transports.http_local_test import Client, served

SHOWN = {"caps": "role", "state": "rev", "meter": "seconds"}


class Clock:
    def __init__(self) -> None:
        self.now = 0.0
        self.asleep: list[tuple[float, asyncio.Future[None]]] = []
        self.back = asyncio.Event()
        self.stopped = asyncio.Event()

    async def sleep(self, seconds: float) -> None:
        woken: asyncio.Future[None] = asyncio.get_running_loop().create_future()
        self.asleep.append((self.now + seconds, woken))
        self.back.set()
        try:
            await woken
        except asyncio.CancelledError:
            self.stopped.set()
            raise

    async def tick(self) -> None:
        waiting = [(due, woken) for due, woken in self.asleep if not woken.done()]
        self.now = min(due for due, _ in waiting)
        self.back.clear()
        for due, woken in waiting:
            if due == self.now:
                woken.set_result(None)
        await self.back.wait()


def measured(seconds: float, /) -> Meter:
    return Meter(0, seconds, 0.1, 0.0, 0.1, True, 1, 20.0, 0, 3.0)


def by_query(request: web.Request, /) -> Role:
    return Role(request.query["as"])


def told(event: tuple[str, Any], /) -> tuple[str, Any]:
    name, data = event
    return name, data[SHOWN[name]]


def test_the_pc_and_the_phone_hear_a_new_sample_at_each_tick_fifteen_a_second(
    request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch
) -> None:
    given, clock = planted(request), Clock()
    monkeypatch.setattr(http_local, "sleep", clock.sleep)
    monkeypatch.setattr(http_local, "meter", lambda: measured(clock.now))

    async def talk(client: Client) -> list[list[tuple[str, Any]]]:
        async with (
            client.get(EVENTS, params={"as": "pc"}) as pc,
            client.get(EVENTS, params={"as": "phone"}) as phone,
            client.get(EVENTS, params={"as": "public"}) as public,
        ):
            for each in (pc, phone, public):
                await heard(each)
                await heard(each)
            ticked: list[list[tuple[str, Any]]] = []
            for _ in range(3):
                await clock.tick()
                ticked.append([told(await heard(pc)), told(await heard(phone))])
            await volume(given[0], 0.3)
            stated = [told(await heard(each)) for each in (pc, phone, public)]
            await clock.tick()
            return [*ticked, stated, [told(await heard(pc)), told(await heard(phone))]]

    meters = [[("meter", pytest.approx(n / 15))] * 2 for n in range(1, 5)]
    assert served(given, by_query, talk) == [
        meters[0],
        meters[1],
        meters[2],
        [("state", 1)] * 3,
        meters[3],
    ]


def test_with_no_meter_the_caps_and_the_state_go_out_alone(
    request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch
) -> None:
    given, clock = planted(request), Clock()
    monkeypatch.setattr(http_local, "sleep", clock.sleep)
    monkeypatch.setattr(http_local, "meter", lambda: None)

    async def talk(client: Client) -> list[tuple[str, Any]]:
        async with client.get(EVENTS, params={"as": "phone"}) as phone:
            first = [await heard(phone), await heard(phone)]
            await clock.tick()
            await clock.tick()
            await volume(given[0], 0.3)
            return [told(each) for each in [*first, await heard(phone)]]

    assert served(given, by_query, talk) == [
        ("caps", "phone"),
        ("state", 0),
        ("state", 1),
    ]


def test_a_stalled_reader_takes_only_the_newest_sample_and_holds_back_no_other(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clock = Clock()
    monkeypatch.setattr(http_local, "meter", lambda: measured(clock.now))

    async def read() -> list[Meter | None]:
        loop = asyncio.get_running_loop()
        stalled, live = Newest(loop), Newest(loop)
        taken: list[Meter | None] = []
        for seconds in (0.1, 0.2, 0.3):
            clock.now = seconds
            stalled.sample()
            live.sample()
            await live.take()
            taken.append(live.sampled())
        await stalled.take()
        return [*taken, stalled.sampled(), stalled.sampled()]

    newest = measured(0.3)
    assert asyncio.run(read()) == [measured(0.1), measured(0.2), newest, newest, None]


def test_the_ticks_of_a_reader_end_when_it_leaves(
    request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch
) -> None:
    clock = Clock()
    monkeypatch.setattr(http_local, "sleep", clock.sleep)

    async def talk(client: Client) -> None:
        async with client.get(EVENTS, params={"as": "pc"}) as pc:
            await heard(pc)
            await heard(pc)
        await asyncio.wait_for(clock.stopped.wait(), 1)

    served(planted(request), by_query, talk)
