import pytest

from ritmelli.features.devices.on_mic_checked import mic_checked
from ritmelli.features.devices.state import DevicesState
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Message, Outcome, State
from ritmelli.ports.sound_device.effects import MicChecked, RunMicSetup

USB = "Mic (Usb)"
HEADSET = "Headset (Bluetooth)"
NOT_READY = Message("devices.mic_not_ready", {"name": USB}, "Couldn't prepare")
PLAY_FAILED = Message("queue.play_failed", {"title": "One"}, "Couldn't play")


@pytest.mark.parametrize(
    ("before", "after"), [(None, None), (NOT_READY, None), (PLAY_FAILED, PLAY_FAILED)]
)
def test_a_mic_with_the_filter_asks_nothing_and_takes_away_only_a_mic_warning(
    before: Message | None, after: Message | None
) -> None:
    shown = State().put(PlaybackState(error=before))
    left = State().put(PlaybackState(error=after))
    assert mic_checked(shown, MicChecked(USB, True)) == Outcome(left)


def test_the_mic_setup_runs_once_for_each_mic_with_no_filter() -> None:
    state, seen = State(), list[tuple[object, ...]]()
    for mic in (USB, HEADSET, USB, HEADSET):
        done = mic_checked(state, MicChecked(mic, False))
        state, error = done.state, done.state[PlaybackState].error
        assert error is not None
        seen.append((done.effects, error.key, error.params))
    assert seen == [
        ((RunMicSetup(USB),), "devices.mic_setup_running", {"name": USB}),
        ((RunMicSetup(HEADSET),), "devices.mic_setup_running", {"name": HEADSET}),
        ((), "devices.mic_not_ready", {"name": USB}),
        ((), "devices.mic_not_ready", {"name": HEADSET}),
    ]
    assert state[DevicesState].mic_setup_for == (USB, HEADSET)
