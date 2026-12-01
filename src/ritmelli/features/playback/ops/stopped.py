from ritmelli.audio.effects import SilenceQuickSounds, StopDeck
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import State


def stopped(state: State, /) -> tuple[State, tuple[StopDeck, SilenceQuickSounds]]:
    effects = (StopDeck(lane="deck.load"), SilenceQuickSounds(lane="quick.find"))
    return state.put(PlaybackState()), effects
