from ritmelli.features.devices.on_devices_not_opened import devices_not_opened
from ritmelli.features.devices.on_waited import waited
from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.ports.sound_device.effects import DevicesNotOpened, OpenDevices

CHOSEN = State().put(DevicesState("Mic", ""))
ENDED = Waited(Wait(2.0, lane="devices.again"), "2026-01-01T00:00:00+00:00")


def test_a_start_with_no_device_asks_for_the_chosen_ones_after_a_turn() -> None:
    started = devices_not_opened(CHOSEN, DevicesNotOpened("no microphone"))
    assert started == Outcome(CHOSEN, effects=(ENDED.of,))
    assert waited(started.state, ENDED) == Outcome(
        CHOSEN, effects=(OpenDevices("Mic", None, lane="devices.retry"),)
    )


def test_a_wait_that_ends_with_a_device_open_opens_nothing() -> None:
    opened = State().put(DevicesState("Mic", "", active_mic="Usb"))
    assert waited(opened, ENDED) == Outcome(opened)
