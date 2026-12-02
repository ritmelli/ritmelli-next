from ritmelli.features.devices.ops.wanted import wanted
from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import State
from ritmelli.ports.sound_device.effects import OpenDevices


def test_a_list_read_with_no_microphone_opens_the_windows_default() -> None:
    devices = DevicesState("Mic", "", outputs=("Phones",))
    assert wanted(State().put(devices)) == OpenDevices("default", None)
