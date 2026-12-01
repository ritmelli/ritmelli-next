import ctypes
import sys
import threading
from pathlib import Path
from types import SimpleNamespace

import pytest

import ritmelli
from ritmelli.ports.process.run import run
from ritmelli.ports.win_volume import com

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Windows COM")

APARTMENT = """
import ctypes, threading
from ritmelli.ports.win_volume.com import enter_com
def apartment():
    kind, qualifier = ctypes.c_int(-1), ctypes.c_int(-1)
    ctypes.windll.ole32.CoGetApartmentType(ctypes.byref(kind), ctypes.byref(qualifier))
    print(kind.value, qualifier.value)
"""
STA_FIRST = """
ctypes.windll.ole32.CoInitializeEx(None, 2); enter_com()
thread = threading.Thread(target=enter_com); thread.start(); thread.join()
enter_com(); import comtypes; apartment()
"""
MTA_FIRST = """
def first():
    import ritmelli.ports.win_volume.run
    apartment(); enter_com()
    import comtypes; apartment()
def second():
    enter_com(); apartment()
for each in (first, second):
    thread = threading.Thread(target=each); thread.start(); thread.join()
"""


def faked(monkeypatch: pytest.MonkeyPatch, result: int) -> list[int]:
    modes: list[int] = []

    def co_initialize_ex(reserved: None, mode: int) -> int:
        modes.append(mode)
        return result

    ole32 = SimpleNamespace(CoInitializeEx=co_initialize_ex)
    monkeypatch.setattr(ctypes.windll, "ole32", ole32)
    monkeypatch.setattr(com, "_entered", threading.local())
    monkeypatch.setitem(sys.__dict__, "coinit_flags", -1)
    return modes


def test_a_thread_enters_once_and_never_leaves(monkeypatch: pytest.MonkeyPatch) -> None:
    modes = faked(monkeypatch, 1)
    for _ in range(3):
        com.enter_com()
    thread = threading.Thread(target=com.enter_com)
    thread.start()
    thread.join()
    assert modes == [0, 0]


@pytest.mark.parametrize(("result", "flags"), [(-2147417850, 2), (0, 0)])
def test_comtypes_will_import_in_the_mode_the_thread_has(
    monkeypatch: pytest.MonkeyPatch, result: int, flags: int
) -> None:
    faked(monkeypatch, result)
    com.enter_com()
    assert sys.__dict__["coinit_flags"] == flags


def test_another_failure_raises_with_its_code(monkeypatch: pytest.MonkeyPatch) -> None:
    faked(monkeypatch, -2147024809)
    with pytest.raises(OSError) as error:
        com.enter_com()
    assert error.value.winerror == -2147024809


@pytest.mark.timeout(15)
@pytest.mark.parametrize(
    ("script", "printed"),
    [(STA_FIRST, "3 0\n"), (MTA_FIRST, "-1 0\n1 0\n1 0\n")],
)
def test_in_a_clean_process_sta_stays_sta_and_each_new_thread_enters_mta(
    monkeypatch: pytest.MonkeyPatch, script: str, printed: str
) -> None:
    monkeypatch.setenv("PYTHONPATH", str(Path(ritmelli.__file__).parents[1]))
    assert run([sys.executable, "-c", APARTMENT + script], 10) == (0, printed)
