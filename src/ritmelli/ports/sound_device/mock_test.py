import pytest

from ritmelli.kernel import Event
from ritmelli.ports.sound_device import run
from ritmelli.ports.sound_device.effects import (
    DeviceListChanged,
    DevicesFailed,
    DevicesNotOpened,
    DevicesOpened,
    OpenDevices,
)
from ritmelli.ports.sound_device.mock import open_devices


def opened(*asked: OpenDevices) -> list[Event]:
    events: list[Event] = []
    for each in asked:
        open_devices(each, events.append)
    return events


def test_the_mock_opens_the_names_asked_and_default_as_a_mock_device() -> None:
    named, default = OpenDevices("IN 1", None), OpenDevices("default", "default")
    assert opened(named, default) == [
        DevicesOpened(of=named, mic="IN 1", headphones=None),
        DevicesOpened(of=default, mic="Mock device", headphones="Mock device"),
    ]


def test_a_name_that_ends_in_broken_fails_for_either_device() -> None:
    mic, out = OpenDevices("IN 1:broken", None), OpenDevices("IN 1", "Out:broken")
    assert opened(mic, out) == [
        DevicesFailed(of=mic, reason="mock device broken"),
        DevicesFailed(of=out, reason="mock device broken"),
    ]


def test_the_events_the_sound_sends_by_itself_go_to_the_devices_feature() -> None:
    sent = (
        DevicesNotOpened(reason="no microphone opened"),
        DeviceListChanged(
            inputs=("IN 1",),
            outputs=("Speakers",),
            default_input="IN 1",
            default_output=None,
        ),
    )
    assert [event.feature for event in sent] == ["devices", "devices"]


def test_the_real_executor_raises_until_the_sound_starts() -> None:
    with pytest.raises(RuntimeError) as error:
        run.open_devices(OpenDevices("default", "default"), print)
    assert str(error.value) == "the sound is not started"
