from ritmelli.audio.effects import DeckMoved
from ritmelli.features.playback.ops.cued import cued
from ritmelli.kernel import Outcome, Result, State, on


@on(DeckMoved)
def deck_moved(state: State, event: DeckMoved, /) -> Outcome[Result]:
    return cued(state, event)
