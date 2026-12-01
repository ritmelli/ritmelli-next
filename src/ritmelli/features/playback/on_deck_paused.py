from ritmelli.audio.effects import DeckPaused
from ritmelli.features.library.state import DeckHeard
from ritmelli.features.playback.ops.held import held
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, Result, State, on


@on(DeckPaused)
def deck_paused(state: State, event: DeckPaused, /) -> Outcome[Result]:
    match state[PlaybackState]:
        case PlaybackState(track=Track(ref=ref), status="paused", starting=False):
            paused, heard = held(state, event), DeckHeard(ref, event.seconds, False)
            return Outcome(paused.state, effects=paused.effects, events=(heard,))
        case _:
            return Outcome(state)
