import sys

import pytest

from ritmelli.kernel import Event
from ritmelli.machine.installed import MIC_TASK
from ritmelli.ports.sound_device import run
from ritmelli.ports.sound_device.effects import (
    DevicesFailed,
    DevicesOpened,
    MicChecked,
    MicSetupEnded,
    OpenDevices,
    RunMicSetup,
)
from ritmelli.ports.sound_device.reopen_test import closing, logged, started
from ritmelli.ports.sound_device.start_test import UMC

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Windows audio devices")


@pytest.mark.parametrize(("target", "filtered"), [(456, True), (0, False)])
def test_open_devices_reopens_the_names_asked_and_tells_the_names_that_opened(
    monkeypatch: pytest.MonkeyPatch,
    request: pytest.FixtureRequest,
    capsys: pytest.CaptureFixture[str],
    target: int,
    filtered: bool,
) -> None:
    log = logged(monkeypatch)
    started(
        monkeypatch, request, log, [closing(log, 1), closing(log, 2)], [123, target]
    )
    capsys.readouterr()
    asked, told = OpenDevices("default", "Out 2"), list[Event]()
    run.open_devices(asked, told.append)
    assert told == [DevicesOpened(asked, UMC, None), MicChecked(UMC, filtered)]
    said = capsys.readouterr().out
    assert said == f"microphone '{UMC}': filter ready: {filtered}\n"
    assert "open default Out 2" in log


def test_devices_that_do_not_open_are_told_with_the_cause(
    monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> None:
    log = logged(monkeypatch)
    error = OSError("Error opening InputStream: Unanticipated host error")
    started(monkeypatch, request, log, [closing(log, 1), error], [123])
    asked, told = OpenDevices("In 9", None), list[Event]()
    run.open_devices(asked, told.append)
    assert told == [DevicesFailed(asked, str(error))]


def test_the_mic_setup_runs_the_mic_task_to_its_end_and_tells_its_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def run_to_end(name: str) -> str:
        return f"{name}: ended with 1"

    monkeypatch.setattr(run, "run_to_end", run_to_end)
    asked, told = RunMicSetup(UMC), list[Event]()
    run.run_mic_setup(asked, told.append)
    assert told == [MicSetupEnded(asked, f"{MIC_TASK}: ended with 1")]
