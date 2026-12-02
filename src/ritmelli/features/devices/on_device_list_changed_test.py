from dataclasses import astuple

import pytest

from ritmelli.features.devices.on_device_list_changed import device_list_changed
from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.sound_device.effects import DeviceListChanged, OpenDevices

NONE_YET = DeviceListChanged((), (), None, None)
NO_MIC = DeviceListChanged((), ("Phones",), None, "Phones")
NO_USB = DeviceListChanged(("Mic",), ("Phones",), "Mic", "Phones")
DESK = DeviceListChanged(("Mic", "Usb"), ("Phones",), "Mic", "Phones")
NO_PHONES = DeviceListChanged(("Mic",), (), "Mic", None)
BOTH_MOVED = DeviceListChanged(("Mic", "Usb"), ("Phones", "Buds"), "Usb", "Buds")


def _listed(chosen: tuple[str, str], listed: DeviceListChanged) -> State:
    return State().put(DevicesState(*chosen, None, None, None, *astuple(listed)))


@pytest.mark.parametrize(
    ("chosen", "before", "after", "opened"),
    [
        (("Usb", "default"), NONE_YET, DESK, ()),
        (("Usb", "default"), DESK, NO_USB, (OpenDevices("default", "default"),)),
        (("Usb", "default"), NO_USB, DESK, (OpenDevices("Usb", "default"),)),
        (("default", "default"), NO_MIC, NO_USB, (OpenDevices("default", "default"),)),
        (("Mic", "default"), NO_PHONES, NO_USB, (OpenDevices("Mic", "default"),)),
        (("Mic", "Phones"), DESK, BOTH_MOVED, ()),
    ],
)
def test_a_list_opens_again_when_a_chosen_device_or_a_default_followed_changes(
    chosen: tuple[str, str],
    before: DeviceListChanged,
    after: DeviceListChanged,
    opened: tuple[OpenDevices, ...],
) -> None:
    assert device_list_changed(_listed(chosen, before), after) == Outcome(
        _listed(chosen, after), effects=opened
    )
