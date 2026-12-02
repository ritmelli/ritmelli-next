import pytest

from ritmelli.features.devices.ops.wanted import wanted
from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import State
from ritmelli.ports.sound_device.effects import OpenDevices


@pytest.mark.parametrize(
    ("headphones", "listed", "opened"),
    [
        ("Phones", (), OpenDevices("Mic", "Phones")),
        ("Phones", ("Usb", "Buds"), OpenDevices("default", "default")),
        ("Phones", ("Mic", "Phones"), OpenDevices("Mic", "Phones")),
        ("", ("Mic", "Phones"), OpenDevices("Mic", None)),
    ],
)
def test_a_chosen_device_missing_from_the_list_read_opens_the_windows_default(
    headphones: str, listed: tuple[str, ...], opened: OpenDevices
) -> None:
    devices = DevicesState("Mic", headphones, inputs=listed, outputs=listed)
    assert wanted(State().put(devices)) == opened
