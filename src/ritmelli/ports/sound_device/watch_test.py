import threading
import time
from collections.abc import Callable

import pytest

from ritmelli.ports.sound_device import watch
from ritmelli.ports.win_volume.run import Devices

FIRST = Devices(("IN 1",), ("Speakers",), "IN 1", "Speakers")
PLUGGED = Devices(("IN 1", "Headset"), ("Speakers", "Headset"), "IN 1", "Headset")


def scripted(laps: list[Devices | OSError]) -> Callable[[], Devices]:
    pending = iter(laps)

    def read() -> Devices:
        lap = next(pending)
        if isinstance(lap, OSError):
            raise lap
        return lap

    return read


def test_each_lap_waits_2_s_and_tells_the_first_list_and_each_change_only(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    laps = [OSError("no endpoint"), FIRST, FIRST, PLUGGED]
    waits: list[float | None] = []

    class Paced(threading.Event):
        def wait(self, timeout: float | None = None) -> bool:
            waits.append(timeout)
            return len(waits) > len(laps) and super().wait()

    monkeypatch.setattr(watch, "Event", Paced)
    told: list[Devices] = []
    watch.watch(scripted(laps), told.append)()
    assert (told, waits) == ([FIRST, PLUGGED], [2.0] * 5)


def test_stop_ends_the_thread_in_the_middle_of_its_wait_within_a_second() -> None:
    before = set(threading.enumerate())
    stop = watch.watch(lambda: FIRST, lambda _: None)
    [thread] = set(threading.enumerate()) - before
    began = time.monotonic()
    stop()
    assert time.monotonic() - began < 1
    assert (thread.daemon, thread.is_alive()) == (True, False)
