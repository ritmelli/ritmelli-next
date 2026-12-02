import sys

import pytest

from ritmelli.kernel import Event
from ritmelli.ports.sound_device import run
from ritmelli.ports.sound_device.effects import (
    DevicesFailed,
    DevicesOpened,
    OpenDevices,
)
from ritmelli.ports.sound_device.reopen_test import closing, logged, started
from ritmelli.ports.sound_device.start_test import UMC

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Windows audio devices")


def test_open_devices_reopens_the_names_asked_and_tells_the_names_that_opened(
    monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> None:
    log = logged(monkeypatch)
    started(monkeypatch, request, log, [closing(log, 1), closing(log, 2)], [123, 456])
    asked, told = OpenDevices("default", "Out 2"), list[Event]()
    run.open_devices(asked, told.append)
    assert told == [DevicesOpened(asked, UMC, None)]
    assert log[-2:] == ["open default Out 2", "use Wasapi 456"]


def test_devices_that_do_not_open_are_told_with_the_cause(
    monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> None:
    log = logged(monkeypatch)
    error = OSError("Error opening InputStream: Unanticipated host error")
    started(monkeypatch, request, log, [closing(log, 1), error], [123])
    asked, told = OpenDevices("In 9", None), list[Event]()
    run.open_devices(asked, told.append)
    assert told == [DevicesFailed(asked, str(error))]
