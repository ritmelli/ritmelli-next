from dataclasses import replace

from ritmelli.features.devices.state import DevicesState
from ritmelli.features.playback.ops.errored import errored
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Outcome, Result, State, message, on
from ritmelli.ports.sound_device.effects import MicChecked, RunMicSetup


@on(MicChecked)
def mic_checked(state: State, event: MicChecked, /) -> Outcome[Result]:
    devices, error = state[DevicesState], state[PlaybackState].error
    if event.filtered:
        warned = error is not None and error.key.startswith("devices.mic_")
        return Outcome(errored(state, None) if warned else state)
    if event.mic in devices.mic_setup_for:
        not_ready = message(__name__, "devices.mic_not_ready", name=event.mic)
        return Outcome(errored(state, not_ready))
    asked = replace(devices, mic_setup_for=(*devices.mic_setup_for, event.mic))
    running = message(__name__, "devices.mic_setup_running", name=event.mic)
    setup = RunMicSetup(event.mic)
    return Outcome(errored(state.put(asked), running), effects=(setup,))
