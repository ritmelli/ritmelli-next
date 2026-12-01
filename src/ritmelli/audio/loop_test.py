import threading
import time

import pytest

from ritmelli.audio.lap_test import Bench, Fake, Opener
from ritmelli.audio.ring import loop


def test_the_loop_laps_until_running_is_false_then_frees_the_voice() -> None:
    ring = Fake(5)
    ring.lost = True
    lap = Bench(Opener(ring)).lap
    running = threading.Event()
    running.set()
    thread = threading.Thread(target=loop, args=(lap, running.is_set), daemon=True)
    thread.start()
    lapped = ring.beat.wait(1.0)
    running.clear()
    thread.join(1.0)
    assert lapped
    assert not thread.is_alive()
    assert ring.calls[-4][0] == "write"
    assert ring.calls[-3:] == [("heartbeat", False), ("target", 0), ("closed", None)]


def test_the_loop_sleeps_2_ms_a_lap(monkeypatch: pytest.MonkeyPatch) -> None:
    lap = Bench(Opener(None)).lap
    slept: list[float] = []
    monkeypatch.setattr(time, "sleep", slept.append)
    loop(lap, lambda: not slept)
    assert slept == [0.002]
