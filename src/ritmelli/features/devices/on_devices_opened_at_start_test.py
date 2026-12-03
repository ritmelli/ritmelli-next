from ritmelli.features.devices.on_devices_opened_at_start import (
    devices_opened_at_start,
)
from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.sound_device.effects import DevicesOpenedAtStart


def test_the_devices_the_sound_started_on_are_the_active_ones() -> None:
    chosen = State().put(DevicesState("Usb", "default", inputs=("Usb Mic",)))
    started = DevicesOpenedAtStart("Usb Mic", "Desk phones")
    after = DevicesState(
        "Usb", "default", "Usb Mic", "Desk phones", inputs=("Usb Mic",)
    )
    assert devices_opened_at_start(chosen, started) == Outcome(State().put(after))
