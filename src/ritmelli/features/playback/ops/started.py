from dataclasses import dataclass, replace
from typing import cast

from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Result, State


@dataclass(frozen=True)
class NowPlaying(Result):
    ref: str
    title: str


def started(state: State, /) -> tuple[State, NowPlaying]:
    deck = state[PlaybackState]
    track = cast(Track, deck.track)
    playing = replace(deck, status="playing")
    return state.put(playing), NowPlaying(track.ref, track.title)
