from dataclasses import replace

from ritmelli.features.playback.ops.clamped import clamped
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.kernel import State
from ritmelli.sources.effects import Resolve
from ritmelli.storage.effects import FindAudio


def load(
    state: State, track: Track, start: float, repeat: bool, /
) -> tuple[State, Resolve | FindAudio]:
    deck = replace(
        state[PlaybackState],
        track=track,
        status="loading",
        error=None,
        repeat=repeat,
        anchor=Anchor(0, clamped(start, track.duration)),
        starting=True,
    )
    record = track.ref.removeprefix("shelf:")
    if record != track.ref:
        return state.put(deck), FindAudio(record, lane="deck.load")
    return state.put(deck), Resolve(track.ref, lane="deck.load")
