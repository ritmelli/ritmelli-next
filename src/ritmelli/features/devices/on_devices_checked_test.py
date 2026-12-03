from ritmelli.features.devices.on_devices_checked import devices_checked
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Message, Outcome, State
from ritmelli.ports.sound_device.effects import CheckDevices, DevicesChecked

UMC = "BEHRINGER UMC 404HD 192k"
HEADSET = "Fone Bluetooth"
WEBCAM = "C920 Pro"
START = CheckDevices(only_recorded=True)
PLAY_FAILED = Message("queue.play_failed", {"title": "One"}, "Couldn't play")


def test_a_check_with_no_silent_device_shows_nothing() -> None:
    shown = State().put(PlaybackState(error=PLAY_FAILED))
    assert devices_checked(shown, DevicesChecked(START, ())) == Outcome(shown)


def test_each_silent_device_is_warned_once_in_a_session() -> None:
    state, warned = State(), list[object]()
    for silent in ((UMC,), (UMC,), (HEADSET, WEBCAM, UMC), (UMC,)):
        done = devices_checked(
            state.put(PlaybackState()), DevicesChecked(START, silent)
        )
        state, error = done.state, done.state[PlaybackState].error
        warned.append(error and (error.key, error.params))
    assert warned == [
        ("devices.silent", {"name": UMC}),
        None,
        ("devices.silent", {"name": f'{HEADSET}", "{WEBCAM}'}),
        None,
    ]
