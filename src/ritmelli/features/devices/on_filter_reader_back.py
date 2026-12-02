from dataclasses import replace

from ritmelli.audio.effects import FilterReaderBack
from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import Outcome, Result, State, on


@on(FilterReaderBack)
def filter_reader_back(state: State, _event: FilterReaderBack, /) -> Outcome[Result]:
    back = replace(state[DevicesState], reader_lost=False, reader_reopens=0)
    return Outcome(state.put(back))
