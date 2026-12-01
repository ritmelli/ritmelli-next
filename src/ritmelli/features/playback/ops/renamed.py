from dataclasses import replace

from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import State


def renamed(state: State, ref: str, title: str, /) -> State:
    deck = state[PlaybackState]
    if deck.track is None or deck.track.ref != ref:
        return state
    return state.put(replace(deck, track=replace(deck.track, title=title)))
