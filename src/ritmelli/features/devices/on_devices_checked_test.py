from ritmelli.features.devices.on_devices_checked import devices_checked
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.sound_device.effects import CheckDevices, DevicesChecked

UMC = "BEHRINGER UMC 404HD 192k"
HEADSET = "Fone Bluetooth"
WEBCAM = "C920 Pro"
START = CheckDevices(only_recorded=True)


def test_a_check_with_no_silent_device_shows_nothing() -> None:
    assert devices_checked(State(), DevicesChecked(START, ())) == Outcome(State())


def test_each_silent_device_is_warned_once_in_a_session() -> None:
    state, warned = State(), list[object]()
    for silent in ((UMC,), (HEADSET, WEBCAM, UMC), (UMC,)):
        done = devices_checked(
            state.put(PlaybackState()), DevicesChecked(START, silent)
        )
        state, error = done.state, done.state[PlaybackState].error
        warned.append(error and (error.key, error.params))
    assert warned == [
        ("devices.silent", {"name": UMC}),
        ("devices.silent", {"name": f'{HEADSET}", "{WEBCAM}'}),
        None,
    ]
