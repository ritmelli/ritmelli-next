import threading
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta, tzinfo
from queue import SimpleQueue

import pytest

from ritmelli.kernel import Event
from ritmelli.ports.clock import run
from ritmelli.ports.clock.effects import Wait, Waited

held: list[threading.Timer] = []


class HeldTimer(threading.Timer):
    def start(self) -> None:
        held.append(self)


@dataclass
class Clock:
    at: datetime

    def now(self, tz: tzinfo) -> datetime:
        return self.at.astimezone(tz)


def test_the_wait_returns_at_once_and_its_event_has_the_time_it_fired(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clock = Clock(datetime(2026, 1, 1, 0, 0, 0, 250000, tzinfo=UTC))
    monkeypatch.setattr(run, "Timer", HeldTimer)
    monkeypatch.setattr(run, "datetime", clock)
    asked = Wait(300.0)
    events: list[Event] = []
    run.wait(asked, events.append)
    [timer] = held
    assert (timer.interval, timer.daemon, events) == (300.0, True, [])
    clock.at += timedelta(seconds=300)
    timer.function()
    assert events == [Waited(asked, "2026-01-01T00:05:00+00:00")]


def test_a_real_wait_of_50_ms_fires_within_a_second_with_a_time_in_utc() -> None:
    asked = Wait(0.05)
    fired: SimpleQueue[Event] = SimpleQueue()
    run.wait(asked, fired.put)
    waited = fired.get(timeout=1)
    assert isinstance(waited, Waited) and waited.of is asked
    assert datetime.fromisoformat(waited.at).utcoffset() == timedelta(0)


def test_a_newer_wait_of_a_lane_cancels_the_timer_of_the_one_it_replaced(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(run, "Timer", HeldTimer)
    newer = Wait(5.0, lane="mix.duck")
    for each in [Wait(30.0, lane="mix.duck"), Wait(30.0), Wait(30.0), newer]:
        run.wait(each, lambda _: None)
    cancelled = [timer.finished.is_set() for timer in held[-4:]]
    assert cancelled == [True, False, False, False]
