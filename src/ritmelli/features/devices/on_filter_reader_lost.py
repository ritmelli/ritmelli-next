from dataclasses import replace

from ritmelli.audio.effects import FilterReaderLost
from ritmelli.features.devices.state import DevicesState
from ritmelli.features.devices.tuning import READER_LOST_S
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait


@on(FilterReaderLost)
def filter_reader_lost(state: State, _event: FilterReaderLost, /) -> Outcome[Result]:
    lost = replace(state[DevicesState], reader_lost=True)
    wait = Wait(READER_LOST_S, lane="devices.reader")
    return Outcome(state.put(lost), effects=(wait,))
