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
    ("lane", "again"),
    [(None, (Wait(2.0, lane="devices.again"),)), ("devices.retry", ())],
)
def test_a_reopen_of_the_rule_that_fails_is_tried_once_more_after_a_turn(
    lane: str | None, again: tuple[Wait, ...]
) -> None:
    failed = DevicesFailed(OpenDevices("Mic", "Phones", lane=lane), "no Mic")
    assert devices_failed(OPEN, failed) == Outcome(CLOSED, effects=again)
