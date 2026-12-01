from dataclasses import dataclass, replace

from ritmelli.features.playback.ops.anchored import anchored
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Result, State


@dataclass(frozen=True)
class NowPlaying(Result):
    ref: str
    title: str


def started(
    state: State, frame: int, seconds: float, /
) -> tuple[State, NowPlaying | None]:
    deck = state[PlaybackState]
    track = deck.track
    if track is None:
        return state, None
    playing = state.put(replace(deck, status="playing"))
    return anchored(playing, frame, seconds), NowPlaying(track.ref, track.title)
