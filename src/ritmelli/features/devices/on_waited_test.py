from ritmelli.features.devices.on_device_list_changed import device_list_changed
from ritmelli.features.devices.on_devices_failed import devices_failed
from ritmelli.features.devices.on_devices_not_opened import devices_not_opened
from ritmelli.features.devices.on_waited import waited
from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.ports.sound_device.effects import (
    DeviceListChanged,
    DevicesFailed,
    DevicesNotOpened,
    OpenDevices,
)

CHOSEN = State().put(DevicesState("Mic", ""))
ENDED = Waited(Wait(2.0, lane="devices.again"), "2026-01-01T00:00:00+00:00")


def test_a_start_with_no_device_asks_for_the_chosen_ones_after_a_turn() -> None:
    started = devices_not_opened(CHOSEN, DevicesNotOpened("no microphone"))
    assert started == Outcome(CHOSEN, effects=(ENDED.of,))
    assert waited(started.state, ENDED) == Outcome(
        State().put(DevicesState("Mic", "", list_reopens=1)),
        effects=(OpenDevices("Mic", None, lane="devices.retry"),),
    )


def test_a_start_with_the_chosen_mic_missing_opens_the_default_on_the_first_list() -> (
    None
):
    listed = device_list_changed(CHOSEN, DeviceListChanged(("Usb",), (), "Usb", None))
    assert listed.effects == (OpenDevices("default", None),)


def test_a_wait_that_ends_with_a_device_open_opens_nothing() -> None:
    opened = State().put(DevicesState("Mic", "", active_mic="Usb"))
    assert waited(opened, ENDED) == Outcome(opened)


def test_a_list_change_that_fails_is_tried_three_times_and_not_four() -> None:
    usb = DevicesState("Usb", "", inputs=("Usb", "Mic"), list_read=True)
    first = device_list_changed(
        State().put(usb), DeviceListChanged(("Mic",), (), "Mic", None)
    )
    listed, retry = (
        OpenDevices("default", None),
        OpenDevices("default", None, lane="devices.retry"),
    )
    failed = devices_failed(first.state, DevicesFailed(listed, "not seen yet"))
    second = waited(failed.state, ENDED)
    failed_again = devices_failed(second.state, DevicesFailed(retry, "not seen yet"))
    third = waited(failed_again.state, ENDED)
    last = devices_failed(third.state, DevicesFailed(retry, "not seen yet"))
    steps = (first, failed, second, failed_again, third, last)
    assert [step.effects for step in steps] == [
        (listed,),
        (ENDED.of,),
        (retry,),
        (ENDED.of,),
        (retry,),
        (),
    ]


def test_a_list_with_no_device_counts_as_read_so_a_default_that_comes_opens() -> None:
    empty = device_list_changed(State(), DeviceListChanged((), (), None, None))
    came = DeviceListChanged(("Mic",), ("Phones",), "Mic", "Phones")
    opened = device_list_changed(empty.state, came)
    assert opened.effects == (OpenDevices("default", "default"),)
