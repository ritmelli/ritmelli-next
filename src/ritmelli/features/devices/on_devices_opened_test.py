from dataclasses import replace

import pytest

from ritmelli.features.devices.on_devices_opened import Chosen, devices_opened
from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.sound_device.effects import DevicesOpened, OpenDevices
from ritmelli.storage.effects import SaveSettings

GONE = DevicesState("Gone", "Phones", inputs=("Mic", "Usb"), outputs=("Buds",))
OPEN = replace(GONE, active_mic="Mic", active_headphones="Buds")


def test_a_reopen_of_the_rule_changes_only_the_devices_open() -> None:
    opened = DevicesOpened(OpenDevices("default", "default"), "Mic", "Buds")
    assert devices_opened(State().put(GONE), opened) == Outcome(State().put(OPEN))


@pytest.mark.parametrize(
    ("mic", "headphones", "chosen"),
    [
        ("default", "default", Chosen("Gone", "Phones")),
        ("Usb", "Buds", Chosen("Usb", "Buds")),
        ("Usb", None, Chosen("Usb", "")),
    ],
)
def test_a_choice_that_opens_saves_the_devices_named_and_keeps_those_left_out(
    mic: str, headphones: str | None, chosen: Chosen
) -> None:
    asked = OpenDevices(mic, headphones, lane="devices.choose")
    after = replace(OPEN, chosen_mic=chosen.mic, chosen_headphones=chosen.headphones)
    assert devices_opened(State().put(GONE), DevicesOpened(asked, "Mic", "Buds")) == (
        Outcome(
            State().put(after),
            effects=(
                SaveSettings("devices.chosen_mic", chosen.mic),
                SaveSettings("devices.chosen_headphones", chosen.headphones),
            ),
            result=chosen,
        )
    )
