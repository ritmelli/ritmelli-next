from ritmelli.audio.effects import LoadDeck
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import State
from ritmelli.sources.effects import Resolved


def play_stream(state: State, resolved: Resolved, /) -> tuple[State, LoadDeck]:
    deck = state[PlaybackState]
    start = 0.0 if deck.anchor is None else deck.anchor.seconds
    return state, LoadDeck(resolved.stream, start, deck.repeat, None, lane="deck.load")
