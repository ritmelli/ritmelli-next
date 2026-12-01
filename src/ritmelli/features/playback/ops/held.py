from ritmelli.audio.effects import DeckPaused
from ritmelli.features.playback.ops.anchored import anchored
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Outcome, Result, State


def held(state: State, event: DeckPaused, /) -> Outcome[Result]:
    deck = state[PlaybackState]
    if deck.status != "paused" or deck.starting:
        return Outcome(state)
    return Outcome(anchored(state, event.frame, event.seconds))
