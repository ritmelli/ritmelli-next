from ritmelli.audio.effects import DeckFailed
from ritmelli.features.queue.ops.stream_failed import stream_failed
from ritmelli.kernel import Outcome, Result, State, on


@on(DeckFailed)
def deck_failed(state: State, event: DeckFailed, /) -> Outcome[Result]:
    return stream_failed(state, event.reason, None)
