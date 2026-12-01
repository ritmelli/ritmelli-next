from ritmelli.audio.effects import DeckFailed
from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.queue.ops.stream_failed import stream_failed
from ritmelli.kernel import Outcome, State, on


@on(DeckFailed)
def deck_failed(state: State, event: DeckFailed, /) -> Outcome[NowPlaying]:
    return stream_failed(state, event.reason, None)
