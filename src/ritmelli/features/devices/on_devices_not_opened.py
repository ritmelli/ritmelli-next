from ritmelli.features.devices.ops.unopened import unopened
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.sound_device.effects import DevicesNotOpened


@on(DevicesNotOpened)
def devices_not_opened(state: State, _event: DevicesNotOpened, /) -> Outcome[Result]:
    return unopened(state)
