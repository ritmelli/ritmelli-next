from ritmelli.audio.effects import DeckStarted
from ritmelli.features.playback.ops.started import NowPlaying, started
from ritmelli.kernel import Outcome, State, on


@on(DeckStarted)
def deck_started(state: State, _event: DeckStarted, /) -> Outcome[NowPlaying]:
    state, now = started(state)
    return Outcome(state, result=now)
