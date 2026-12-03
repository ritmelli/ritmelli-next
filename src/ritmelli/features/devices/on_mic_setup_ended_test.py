from ritmelli.features.devices.on_mic_setup_ended import mic_setup_ended
from ritmelli.features.devices.state import DevicesState
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.sound_device.effects import MicSetupEnded, OpenDevices, RunMicSetup

USB = "Mic (Usb)"
CHOSEN = State().put(DevicesState(USB, "Phones"))


def test_a_mic_setup_that_ended_opens_the_chosen_devices_again() -> None:
    ended = MicSetupEnded(RunMicSetup(USB), None)
    reopen = OpenDevices(USB, "Phones")
    assert mic_setup_ended(CHOSEN, ended) == Outcome(CHOSEN, effects=(reopen,))


def test_a_mic_setup_that_failed_says_the_mic_is_not_ready_and_opens_nothing() -> None:
    ended = MicSetupEnded(RunMicSetup(USB), "the task ran past 92 s")
    done = mic_setup_ended(CHOSEN, ended)
    error = done.state[PlaybackState].error
    assert error is not None and done.effects == ()
    assert (error.key, error.params) == ("devices.mic_not_ready", {"name": USB})
