from ritmelli.audio.effects import DeckMoved
from ritmelli.features.playback.ops.anchored import anchored
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Outcome, Result, State, on


@on(DeckMoved)
def deck_moved(state: State, event: DeckMoved, /) -> Outcome[Result]:
    deck = state[PlaybackState]
    if deck.starting or deck.status not in ("playing", "paused"):
        return Outcome(state)
    return Outcome(anchored(state, event.frame, event.seconds))
