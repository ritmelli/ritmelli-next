import json
import sys
import threading
from collections.abc import Sequence

import pytest

from ritmelli.kernel import Event
from ritmelli.machine.installed import MIC_MODE
from ritmelli.ports.sound_device import run
from ritmelli.ports.sound_device.effects import CheckDevices, DevicesChecked

UMC = "BEHRINGER UMC 404HD 192k"
UMC_IN = f"IN 1-2 ({UMC})"
UMC_OUT = f"OUT 1-2 ({UMC})"
START = CheckDevices(only_recorded=True)
AFTER_SETUP = CheckDevices(only_recorded=False)


class Apart:
    def __init__(self, monkeypatch: pytest.MonkeyPatch, out: str | None) -> None:
        self.argv: list[str] = []
        self.out = out
        self.release = threading.Event()
        monkeypatch.setattr(run, "run", self.run)

    def run(self, argv: Sequence[str], timeout: float) -> tuple[int, str]:
        self.argv = [*argv]
        self.release.wait(5)
        if self.out is None:
            raise TimeoutError(f"ran past {timeout} s")
        return 0, self.out


def checked(apart: Apart, effect: CheckDevices) -> list[Event]:
    before, told = set(threading.enumerate()), list[Event]()
    run.check_devices(effect, told.append)
    (thread,) = set(threading.enumerate()) - before
    assert thread.daemon and told == []
    apart.release.set()
    thread.join(5)
    return told


def test_the_start_checks_apart_only_the_recorded_silent_devices(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delattr(sys, "frozen", raising=False)
    monkeypatch.setattr(run, "recorded", lambda: [UMC_IN, UMC_OUT])
    found = {"checked": [UMC_IN, UMC_OUT], "silent": [UMC_IN, UMC_OUT], "failed": []}
    apart = Apart(monkeypatch, f"a line of PortAudio\n{json.dumps(found)}\n")
    told = checked(apart, START)
    named = [f"--aparelho={UMC_IN}", f"--aparelho={UMC_OUT}"]
    module = [sys.executable, "-m", "ritmelli.app"]
    assert apart.argv == [*module, MIC_MODE, "confere", *named]
    assert told == [DevicesChecked(START, (UMC,))]
    said = f"devices: 2 recorded silent\ndevices: silent: '{UMC}'\n"
    assert capsys.readouterr().out == said


def test_with_no_silent_device_recorded_the_start_checks_nothing(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(run, "recorded", list)
    before, told = set(threading.enumerate()), list[Event]()
    run.check_devices(START, told.append)
    assert (set(threading.enumerate()) - before, told) == (set(), [])
    assert capsys.readouterr().out == "devices: 0 recorded silent\n"


def test_after_the_mic_setup_the_exe_checks_every_device(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(run, "recorded", lambda: [UMC_IN])
    found = {"checked": [UMC_IN, UMC_OUT], "silent": [], "failed": []}
    apart = Apart(monkeypatch, json.dumps(found))
    told = checked(apart, AFTER_SETUP)
    assert apart.argv == [sys.executable, MIC_MODE, "confere"]
    assert (told, capsys.readouterr().out) == ([DevicesChecked(AFTER_SETUP, ())], "")


def test_a_check_that_fails_warns_nothing_and_says_why(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    told = checked(Apart(monkeypatch, None), AFTER_SETUP)
    said = "devices: not checked (TimeoutError('ran past 30.0 s'))\n"
    assert (told, capsys.readouterr().out) == ([], said)
