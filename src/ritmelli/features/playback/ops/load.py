from dataclasses import replace

from ritmelli.features.playback.ops.clamped import clamped
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.kernel import State
from ritmelli.sources.effects import Resolve


def load(
    state: State, track: Track, start: float, repeat: bool, /
) -> tuple[State, Resolve]:
    deck = replace(
        state[PlaybackState],
        track=track,
        status="loading",
        error=None,
        repeat=repeat,
        anchor=Anchor(0, clamped(start, track.duration)),
        starting=True,
    )
    return state.put(deck), Resolve(track.ref, lane="deck.load")
