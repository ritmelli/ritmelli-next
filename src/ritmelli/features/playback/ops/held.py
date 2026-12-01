from ritmelli.audio.effects import DeckPaused
from ritmelli.features.library.ops.stopped_at import stopped_at
from ritmelli.features.playback.ops.anchored import anchored
from ritmelli.features.playback.ops.positioned import positioned
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Outcome, Result, State


def held(state: State, event: DeckPaused, /) -> Outcome[Result]:
    track = positioned(state)
    if track is None or state[PlaybackState].status != "paused":
        return Outcome(state)
    state, save = stopped_at(state, track.ref, event.seconds)
    return Outcome(anchored(state, event.frame, event.seconds), effects=save)
