from ritmelli.features.playback.ops.errored import errored
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.advance import advance
from ritmelli.features.transition.state import DeckChanged
from ritmelli.kernel import Outcome, Result, State


def went_on(state: State, /) -> Outcome[Result] | None:
    error = state[PlaybackState].error
    advanced = advance(state)
    if advanced is None:
        return None
    state, _, resolve = advanced
    changed = (DeckChanged(moved=True),)
    return Outcome(errored(state, error), effects=(resolve,), events=changed)
