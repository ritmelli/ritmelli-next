from dataclasses import replace

from ritmelli.features.devices.ops.warned import warned
from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.sound_device.effects import DevicesOpenedAtStart


@on(DevicesOpenedAtStart)
def devices_opened_at_start(
    state: State, event: DevicesOpenedAtStart, /
) -> Outcome[Result]:
    started = replace(
        state[DevicesState], active_mic=event.mic, active_headphones=event.headphones
    )
    return Outcome(warned(state.put(started), event.mic, event.headphones))
