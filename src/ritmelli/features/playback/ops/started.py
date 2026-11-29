from dataclasses import dataclass, replace

from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Result, State


@dataclass(frozen=True)
class NowPlaying(Result):
    ref: str
    title: str


def started(state: State, /) -> tuple[State, NowPlaying]:
    deck = state[PlaybackState]
    if (track := deck.track) is None:
        raise LookupError("The deck started with no track on it.")
    playing = replace(deck, status="playing")
    return state.put(playing), NowPlaying(track.ref, track.title)
