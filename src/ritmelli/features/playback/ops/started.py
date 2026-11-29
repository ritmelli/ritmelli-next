from dataclasses import dataclass, replace

from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Result, State


@dataclass(frozen=True)
class NowPlaying(Result):
    ref: str
    title: str


def started(state: State, /) -> tuple[State, NowPlaying | None]:
    deck = state[PlaybackState]
    track = deck.track
    if track is None:
        return state, None
    playing = replace(deck, status="playing")
    return state.put(playing), NowPlaying(track.ref, track.title)
