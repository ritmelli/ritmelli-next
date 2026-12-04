from dataclasses import replace

from ritmelli.features.devices.state import DevicesState
from ritmelli.features.playback.ops.errored import errored
from ritmelli.kernel import Outcome, Result, State, message, on
from ritmelli.ports.sound_device.effects import DevicesChecked


@on(DevicesChecked)
def devices_checked(state: State, event: DevicesChecked, /) -> Outcome[Result]:
    devices = state[DevicesState]
    new = tuple(each for each in event.silent if each not in devices.silent_warned)
    if not new:
        return Outcome(state)
    warned = replace(devices, silent_warned=(*devices.silent_warned, *new))
    warning = message(__name__, "devices.silent", name='", "'.join(new))
    return Outcome(errored(state.put(warned), warning))
