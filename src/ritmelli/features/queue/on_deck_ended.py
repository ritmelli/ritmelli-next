from ritmelli.audio.effects import DeckEnded
from ritmelli.features.playback.ops.ended import ended
from ritmelli.features.playback.ops.errored import errored
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.advance import advance
from ritmelli.kernel import Outcome, Result, State, on


@on(DeckEnded)
def deck_ended(state: State, event: DeckEnded, /) -> Outcome[Result]:
    error = state[PlaybackState].error
    advanced = advance(state)
    if advanced is None:
        return Outcome(ended(state, event.frame, event.seconds))
    state, _, resolve = advanced
    return Outcome(errored(state, error), effects=(resolve,))
