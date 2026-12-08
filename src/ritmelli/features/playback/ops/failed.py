from dataclasses import replace

from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Message, State


def failed(state: State, error: Message, /) -> State:
    deck = replace(
        state[PlaybackState],
        track=None,
        status="idle",
        error=error,
        starting=False,
        load_sent=False,
    )
    return state.put(deck)
