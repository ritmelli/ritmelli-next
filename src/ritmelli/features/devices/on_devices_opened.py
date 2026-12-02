from dataclasses import dataclass, replace

from ritmelli.features.devices.ops.wanted import wanted
from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.sound_device.effects import DevicesOpened
from ritmelli.storage.effects import SaveSettings


@dataclass(frozen=True)
class Chosen(Result):
    mic: str
    headphones: str


@on(DevicesOpened)
def devices_opened(state: State, event: DevicesOpened, /) -> Outcome[Chosen]:
    devices = state[DevicesState]
    opened = replace(devices, active_mic=event.mic, active_headphones=event.headphones)
    asked, kept = event.of, wanted(state)
    if asked.lane != "devices.choose":
        return Outcome(state.put(opened))
    mic = devices.chosen_mic if asked.mic == kept.mic else asked.mic
    headphones = asked.headphones or ""
    if asked.headphones == kept.headphones:
        headphones = devices.chosen_headphones
    chosen = replace(opened, chosen_mic=mic, chosen_headphones=headphones)
    saved = (
        SaveSettings("devices.chosen_mic", mic),
        SaveSettings("devices.chosen_headphones", headphones),
    )
    return Outcome(state.put(chosen), effects=saved, result=Chosen(mic, headphones))
