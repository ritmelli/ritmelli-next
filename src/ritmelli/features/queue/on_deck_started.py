from ritmelli.audio.effects import DeckStarted
from ritmelli.features.playback.ops.started import NowPlaying, started
from ritmelli.kernel import Outcome, State, on


@on(DeckStarted)
def deck_started(state: State, event: DeckStarted, /) -> Outcome[NowPlaying]:
    state, now = started(state, event.frame, event.seconds)
    return Outcome(state, result=now)
