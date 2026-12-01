from ritmelli.features.playback.ops.load import load
from ritmelli.features.queue.ops.retire import retire
from ritmelli.features.queue.state import DeckAsked
from ritmelli.kernel import Outcome, Result, State, on


@on(DeckAsked)
def deck_asked(state: State, event: DeckAsked, /) -> Outcome[Result]:
    state, resolve = load(retire(state), event.track, event.start, event.repeat)
    return Outcome(state, effects=(resolve,))
