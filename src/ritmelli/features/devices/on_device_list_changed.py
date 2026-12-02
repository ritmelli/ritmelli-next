from dataclasses import asdict, replace

from ritmelli.features.devices.ops.wanted import DEFAULT, wanted
from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.sound_device.effects import DeviceListChanged


@on(DeviceListChanged)
def device_list_changed(state: State, event: DeviceListChanged, /) -> Outcome[Result]:
    before = state[DevicesState]
    listed = replace(before, **asdict(event), list_read=True)
    asked = wanted(state.put(listed))
    moved = (asked.mic == DEFAULT and event.default_input != before.default_input) or (
        asked.headphones == DEFAULT and event.default_output != before.default_output
    )
    if not event.inputs or (
        asked == wanted(state) and (not before.list_read or not moved)
    ):
        return Outcome(state.put(listed))
    counted = replace(listed, reader_lost=False, reader_reopens=0, list_reopens=1)
    return Outcome(state.put(counted), effects=(asked,))
