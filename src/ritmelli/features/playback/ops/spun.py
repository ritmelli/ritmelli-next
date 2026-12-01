from ritmelli.audio.effects import DeckResumed
from ritmelli.features.library.state import DeckHeard
from ritmelli.features.playback.ops.anchored import anchored
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, Result, State


def spun(state: State, event: DeckResumed, /) -> Outcome[Result]:
    match state[PlaybackState]:
        case PlaybackState(track=Track(ref=ref), status="playing"):
            going = anchored(state, event.frame, event.seconds)
            return Outcome(going, events=(DeckHeard(ref, event.seconds, True),))
        case _:
            return Outcome(state)
