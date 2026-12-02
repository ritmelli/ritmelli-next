from ritmelli.features.devices.ops.unopened import unopened
from ritmelli.features.devices.ops.wanted import wanted
from ritmelli.features.devices.state import DevicesState
from ritmelli.features.devices.tuning import LIST_TRIES
from ritmelli.kernel import Outcome, Rejected, Result, State, on
from ritmelli.ports.sound_device.effects import DevicesFailed


@on(DevicesFailed)
def devices_failed(state: State, event: DevicesFailed, /) -> Outcome[Result]:
    closed = unopened(state)
    match event.of.lane:
        case "devices.choose" | "devices.choose_mic" | "devices.choose_headphones":
            refused = Rejected("devices.not_opened", detail=event.reason)
            return Outcome(closed.state, effects=(wanted(state),), rejected=refused)
        case "devices.reader_reopen":
            return Outcome(closed.state)
        case _ if state[DevicesState].list_reopens >= LIST_TRIES:
            return Outcome(closed.state)
        case _:
            return closed
