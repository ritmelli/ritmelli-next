from dataclasses import dataclass, replace

from ritmelli.audio.effects import PauseDeck
from ritmelli.features.playback.ops.anchored import anchored
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Result, State


@dataclass(frozen=True)
class NowPlaying(Result):
    ref: str
    title: str


def started(
    state: State, frame: int, seconds: float, /
) -> tuple[State, NowPlaying | None, tuple[PauseDeck, ...]]:
    deck = state[PlaybackState]
    track = deck.track
    if track is None:
        return state, None, ()
    held = deck.status == "paused"
    deck = replace(deck, status="paused" if held else "playing", starting=False)
    now = NowPlaying(track.ref, track.title)
    pause = (PauseDeck(),) if held else ()
    return anchored(state.put(deck), frame, seconds), now, pause
