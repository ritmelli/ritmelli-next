import ctypes
import sys
from pathlib import Path

import pytest

import ritmelli
from ritmelli.ports.process.run import run
from ritmelli.ports.realtime.run import (
    above_normal,
    high_priority,
    sound_thread,
    trim_memory,
)

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Windows priorities")

NORMAL = 0
CHILD = f"""
import ctypes, sys
from {above_normal.__module__} import above_normal
me = ctypes.c_void_p(ctypes.WinDLL("kernel32").GetCurrentProcess())
ctypes.WinDLL("kernel32").SetPriorityClass(me, int(sys.argv[1]))
above_normal()
print(ctypes.WinDLL("kernel32").GetPriorityClass(me))
"""
HIGH = f"""
import ctypes
from {high_priority.__module__} import high_priority
kernel = ctypes.WinDLL("kernel32")
me = ctypes.c_void_p(kernel.GetCurrentProcess())
high_priority()
throttling = (ctypes.c_ulong * 3)(1)
kernel.GetProcessInformation(me, 4, throttling, ctypes.sizeof(throttling))
print(kernel.GetPriorityClass(me), throttling[1], throttling[2])
"""
TRIM = f"""
import ctypes
from {trim_memory.__module__} import trim_memory
class Counters(ctypes.Structure):
    _fields_ = [("cb", ctypes.c_ulong), ("faults", ctypes.c_ulong),
                ("peak", ctypes.c_size_t), ("working_set", ctypes.c_size_t),
                ("rest", ctypes.c_size_t * 6)]
def working_set():
    counters = Counters(ctypes.sizeof(Counters))
    me = ctypes.c_void_p(ctypes.WinDLL("kernel32").GetCurrentProcess())
    ctypes.WinDLL("psapi").GetProcessMemoryInfo(me, ctypes.byref(counters), counters.cb)
    return counters.working_set
held = b"x" * (50 << 20)
before = working_set()
trim_memory()
print(before - working_set())
"""


def thread_priority() -> int:
    kernel = ctypes.WinDLL("kernel32")
    return kernel.GetThreadPriority(ctypes.c_void_p(kernel.GetCurrentThread()))


def test_the_thread_runs_as_pro_audio_with_a_1_ms_timer_until_undone(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked: list[str] = []

    class Winmm:
        def timeBeginPeriod(self, ms: int) -> None:
            asked.append(f"begin {ms}")

        def timeEndPeriod(self, ms: int) -> None:
            asked.append(f"end {ms}")

    real = ctypes.WinDLL

    def dll(name: str) -> object:
        return Winmm() if name == "winmm" else real(name)

    monkeypatch.setattr(ctypes, "WinDLL", dll)
    before = thread_priority()
    undo = sound_thread()
    during = thread_priority()
    undo()
    after = thread_priority()
    assert (before, after) == (NORMAL, NORMAL)
    assert during > NORMAL
    assert asked == ["begin 1", "end 1"]


@pytest.mark.timeout(10)
@pytest.mark.parametrize(("born", "left"), [(0x20, 0x8000), (0x4000, 0x4000)])
def test_above_normal_raises_only_a_normal_process(
    monkeypatch: pytest.MonkeyPatch, born: int, left: int
) -> None:
    monkeypatch.setenv("PYTHONPATH", str(Path(ritmelli.__file__).parents[1]))
    argv = [sys.executable, "-B", "-c", CHILD, str(born)]
    assert run(argv, 5) == (0, f"{left}\n")


@pytest.mark.timeout(10)
def test_high_priority_sets_the_high_class_and_keeps_the_speed_from_eco_qos(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("PYTHONPATH", str(Path(ritmelli.__file__).parents[1]))
    assert run([sys.executable, "-B", "-c", HIGH], 5) == (0, "128 1 0\n")


@pytest.mark.timeout(10)
def test_trim_memory_takes_the_untouched_pages_out_of_the_working_set(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("PYTHONPATH", str(Path(ritmelli.__file__).parents[1]))
    code, dropped = run([sys.executable, "-B", "-c", TRIM], 5)
    assert code == 0
    assert int(dropped) > 20 << 20
