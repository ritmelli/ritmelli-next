from ritmelli.features.devices.list_devices import DeviceList, ListDevices
from ritmelli.features.devices.on_device_list_changed import device_list_changed
from ritmelli.kernel import Outcome, State
from ritmelli.ports.sound_device.effects import DeviceListChanged
from ritmelli.testing import run


def test_after_two_lists_in_a_row_the_devices_listed_are_the_second() -> None:
    first = DeviceListChanged(("Mic",), ("Phones",), "Mic", "Phones")
    second = DeviceListChanged(("Mic", "Usb"), (), "Usb", None)
    listed = device_list_changed(device_list_changed(State(), first).state, second)
    assert run(listed.state, ListDevices()) == Outcome(
        listed.state, result=DeviceList(("Mic", "Usb"), (), "Usb", None)
    )
