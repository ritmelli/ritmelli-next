from dataclasses import asdict, replace

from ritmelli.features.devices.ops.wanted import DEFAULT, wanted
from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.sound_device.effects import DeviceListChanged


@on(DeviceListChanged)
def device_list_changed(state: State, event: DeviceListChanged, /) -> Outcome[Result]:
    before = state[DevicesState]
    listed = state.put(replace(before, **asdict(event)))
    asked = wanted(listed)
    moved = (asked.mic == DEFAULT and event.default_input != before.default_input) or (
        asked.headphones == DEFAULT and event.default_output != before.default_output
    )
    none_listed = not (before.inputs or before.outputs)
    if not event.inputs or (asked == wanted(state) and (none_listed or not moved)):
        return Outcome(listed)
    return Outcome(listed, effects=(asked,))
