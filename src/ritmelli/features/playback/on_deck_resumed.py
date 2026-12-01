from ritmelli.audio.effects import DeckResumed
from ritmelli.features.playback.ops.anchored import anchored
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Outcome, Result, State, on


@on(DeckResumed)
def deck_resumed(state: State, event: DeckResumed, /) -> Outcome[Result]:
    if state[PlaybackState].status != "playing":
        return Outcome(state)
    return Outcome(anchored(state, event.frame, event.seconds))
