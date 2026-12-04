from dataclasses import replace

import pytest

from ritmelli.features.devices.on_devices_opened_at_start import (
    devices_opened_at_start,
)
from ritmelli.features.devices.state import DevicesState
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Message, Outcome, State
from ritmelli.ports.sound_device.effects import DevicesOpenedAtStart

MISSING = Message("devices.missing_mic", {"name": "Usb", "given": "Mic"}, "Couldn't")
UNOPENED = Message("devices.unopened", {"detail": "no device"}, "Couldn't start")
NOT_READY = Message("devices.mic_not_ready", {"name": "Usb Mic"}, "Couldn't prepare")
PLAY_FAILED = Message("queue.play_failed", {"title": "One"}, "Couldn't play")


def test_the_devices_the_sound_started_on_are_active_and_the_missing_mic_is_said() -> (
    None
):
    chosen = State().put(DevicesState("Usb", "default", inputs=("Usb Mic",)))
    started = DevicesOpenedAtStart("Usb Mic", "Desk phones")
    after = DevicesState(
        "Usb", "default", "Usb Mic", "Desk phones", inputs=("Usb Mic",)
    )
    said = Message(
        "devices.missing_mic",
        {"name": "Usb", "given": "Usb Mic"},
        'Couldn\'t find the microphone "Usb"; using "Usb Mic" until it\'s reconnected.',
    )
    assert devices_opened_at_start(chosen, started) == Outcome(
        State().put(after).put(PlaybackState(error=said))
    )


@pytest.mark.parametrize(
    ("before", "after"),
    [
        (MISSING, None),
        (UNOPENED, None),
        (NOT_READY, NOT_READY),
        (PLAY_FAILED, PLAY_FAILED),
    ],
)
def test_the_chosen_devices_opened_take_away_only_a_warning_of_this_rule(
    before: Message, after: Message | None
) -> None:
    chosen = DevicesState("Usb Mic", "Phones")
    shown = State().put(chosen).put(PlaybackState(error=before))
    opened = replace(chosen, active_mic="Usb Mic", active_headphones="Phones")
    left = State().put(opened).put(PlaybackState(error=after))
    started = DevicesOpenedAtStart("Usb Mic", "Phones")
    assert devices_opened_at_start(shown, started) == Outcome(left)
