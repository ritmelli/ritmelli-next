from dataclasses import replace

from ritmelli.audio.effects import GainAimed
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Outcome, Result, State, on


@on(GainAimed)
def gain_aimed(state: State, event: GainAimed, /) -> Outcome[Result]:
    deck = replace(state[PlaybackState], gain_db=round(event.db, 1))
    return Outcome(state.put(deck))
