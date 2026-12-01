from ritmelli.audio.effects import DeckPaused
from ritmelli.features.playback.ops.held import held
from ritmelli.kernel import Outcome, Result, State, on


@on(DeckPaused)
def deck_paused(state: State, event: DeckPaused, /) -> Outcome[Result]:
    return held(state, event)
