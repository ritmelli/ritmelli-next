from dataclasses import dataclass

from ritmelli.audio.effects import WaveformDrawn
from ritmelli.kernel import Outcome, Result, State, on


@dataclass(frozen=True)
class Columns(Result):
    columns: str


@on(WaveformDrawn)
def waveform_drawn(state: State, event: WaveformDrawn, /) -> Outcome[Columns]:
    return Outcome(state, result=Columns(event.columns))
