import pytest

from ritmelli.features.devices.on_devices_failed import devices_failed
from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.ports.sound_device.effects import DevicesFailed, OpenDevices

OPEN = State().put(DevicesState("Mic", "Phones", "Mic", "Phones"))
CLOSED = State().put(DevicesState("Mic", "Phones"))


@pytest.mark.parametrize(
    "lane", ["devices.choose", "devices.choose_mic", "devices.choose_headphones"]
)
def test_a_choice_that_fails_keeps_the_choice_unsaved_and_opens_it_again(
    lane: str,
) -> None:
    asked = OpenDevices("Usb", "Phones", lane=lane)
    assert devices_failed(OPEN, DevicesFailed(asked, "no Usb")) == Outcome(
        CLOSED,
        effects=(OpenDevices("Mic", "Phones"),),
        rejected=Rejected("devices.not_opened", detail="no Usb"),
    )


@pytest.mark.parametrize(
    ("lane", "tried", "again"),
    [
        (None, 2, (Wait(2.0, lane="devices.again"),)),
        ("devices.retry", 3, ()),
        ("devices.reader_reopen", 0, ()),
    ],
)
def test_a_reopen_that_fails_waits_a_turn_while_the_list_change_has_tries_left(
    lane: str | None, tried: int, again: tuple[Wait, ...]
) -> None:
    failed = DevicesFailed(OpenDevices("Mic", "Phones", lane=lane), "no Mic")
    counted = State().put(
        DevicesState("Mic", "Phones", "Mic", "Phones", list_reopens=tried)
    )
    closed = State().put(DevicesState("Mic", "Phones", list_reopens=tried))
    assert devices_failed(counted, failed) == Outcome(closed, effects=again)
