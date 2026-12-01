from ritmelli.audio.effects import LoadDeck
from ritmelli.kernel import State
from ritmelli.sources.effects import Resolved


def play_stream(state: State, resolved: Resolved, /) -> tuple[State, LoadDeck]:
    return state, LoadDeck(resolved.stream, 0.0, False, None, lane="deck.load")
