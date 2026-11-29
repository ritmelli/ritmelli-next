from dataclasses import replace

from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import State
from ritmelli.sources.effects import Resolve


def load(state: State, track: Track, /) -> tuple[State, Resolve]:
    deck = replace(state[PlaybackState], track=track, status="loading", error=None)
    return state.put(deck), Resolve(track.ref, lane="deck.load")
