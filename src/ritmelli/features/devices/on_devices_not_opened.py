from ritmelli.features.devices.ops.unopened import unopened
from ritmelli.features.playback.ops.errored import errored
from ritmelli.kernel import Outcome, Result, State, message, on
from ritmelli.ports.sound_device.effects import DevicesNotOpened


@on(DevicesNotOpened)
def devices_not_opened(state: State, event: DevicesNotOpened, /) -> Outcome[Result]:
    closed = unopened(state)
    said = message(__name__, "devices.unopened", detail=event.reason)
    return Outcome(errored(closed.state, said), closed.effects)
