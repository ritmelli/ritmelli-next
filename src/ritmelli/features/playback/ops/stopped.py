from dataclasses import replace

from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import State


def stopped(state: State, /) -> State:
    deck = replace(state[PlaybackState], track=None, status="idle", anchor=None)
    return state.put(deck)
