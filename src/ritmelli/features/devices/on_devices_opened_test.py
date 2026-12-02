from dataclasses import replace

import pytest

from ritmelli.features.devices.choose_devices import ChooseDevices
from ritmelli.features.devices.on_devices_opened import devices_opened
from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.sound_device.effects import DevicesOpened, OpenDevices
from ritmelli.storage.effects import SaveSettings
from ritmelli.testing import run

GONE = DevicesState("Gone", "Phones", inputs=("Mic", "Usb"), outputs=("Buds",))
OPEN = replace(GONE, active_mic="Mic", active_headphones="Buds")
LOST = replace(GONE, reader_lost=True, reader_reopens=1)


@pytest.mark.parametrize(
    ("lane", "after"),
    [
        (None, OPEN),
        (
            "devices.reader_reopen",
            replace(LOST, active_mic="Mic", active_headphones="Buds"),
        ),
    ],
)
def test_a_reopen_ends_the_count_of_a_lost_reader_unless_that_rule_asked_for_it(
    lane: str | None, after: DevicesState
) -> None:
    opened = DevicesOpened(OpenDevices("default", "default", lane=lane), "Mic", "Buds")
    assert devices_opened(State().put(LOST), opened) == Outcome(State().put(after))


def test_a_choice_that_names_no_device_opens_nothing() -> None:
    assert run(GONE, ChooseDevices()) == Outcome(State().put(GONE))


@pytest.mark.parametrize(
    ("sent", "mic", "headphones"),
    [
        (ChooseDevices("default"), "default", "Phones"),
        (ChooseDevices(headphones="default"), "Gone", "default"),
        (ChooseDevices("Usb", ""), "Usb", ""),
    ],
)
def test_a_choice_that_opens_saves_the_devices_named_and_keeps_those_left_out(
    sent: ChooseDevices, mic: str, headphones: str
) -> None:
    asked = run(GONE, sent).reply_on
    assert isinstance(asked, OpenDevices)
    after = replace(OPEN, chosen_mic=mic, chosen_headphones=headphones)
    saved = (
        SaveSettings("devices.chosen_mic", mic),
        SaveSettings("devices.chosen_headphones", headphones),
    )
    opened = devices_opened(State().put(GONE), DevicesOpened(asked, "Mic", "Buds"))
    assert opened == Outcome(State().put(after), effects=saved)
