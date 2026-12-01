from ritmelli.audio.effects import DeckResumed
from ritmelli.features.playback.ops.spun import spun
from ritmelli.kernel import Outcome, Result, State, on


@on(DeckResumed)
def deck_resumed(state: State, event: DeckResumed, /) -> Outcome[Result]:
    return spun(state, event)
