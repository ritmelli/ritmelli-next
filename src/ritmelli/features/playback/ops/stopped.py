from dataclasses import replace

from ritmelli.audio.effects import StopDeck
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import State


def stopped(state: State, /) -> tuple[State, StopDeck]:
    deck = replace(state[PlaybackState], track=None, status="idle")
    return state.put(deck), StopDeck(lane="deck.load")
