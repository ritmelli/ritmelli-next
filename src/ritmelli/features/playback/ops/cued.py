from dataclasses import replace

from ritmelli.audio.effects import DeckMoved
from ritmelli.features.playback.ops.anchored import anchored
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Outcome, Result, State


def cued(state: State, event: DeckMoved, /) -> Outcome[Result]:
    deck = state[PlaybackState]
    if deck.starting or deck.status not in ("playing", "paused", "ended"):
        return Outcome(state)
    if deck.status == "ended":
        state = state.put(replace(deck, status="playing"))
    return Outcome(anchored(state, event.frame, event.seconds))
