from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.queue.ops.advance import advance
from ritmelli.features.transition.state import DeckChanged
from ritmelli.kernel import Outcome, State


def went_ahead(state: State, /, qid: str | None = None) -> Outcome[NowPlaying] | None:
    advanced = advance(state, qid=qid)
    if advanced is None:
        return None
    state, read, resolve = advanced
    changed = (DeckChanged(moved=True),)
    return Outcome(state, effects=read, events=changed, reply_on=resolve)
